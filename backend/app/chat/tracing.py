import os
from loguru import logger
from langchain_core.callbacks.manager import CallbackManager
from langsmith import Client

def configure_tracing(project_name: str = "FDE-System-RAG") -> None:
    """
    Enables environment-level LangSmith tracing for all LangChain/LangGraph calls.
    """
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_PROJECT"] = project_name
    try:
        client = Client()
        logger.info(f"LangSmith tracing configured for project: {project_name}")
    except Exception as e:
        logger.warning(f"LangSmith configuration skipped: {e}")

def get_langfuse_callback():
    """
    Instantiates and returns the Langfuse CallbackHandler for LangChain/LangGraph execution.
    Conforms to Langfuse v4+ best practices.
    """
    from app.config import settings
    if settings.langfuse_public_key and settings.langfuse_secret_key:
        if "mock-key" not in settings.langfuse_public_key and settings.langfuse_public_key != "":
            try:
                os.environ["LANGFUSE_PUBLIC_KEY"] = settings.langfuse_public_key
                os.environ["LANGFUSE_SECRET_KEY"] = settings.langfuse_secret_key
                host_url = settings.langfuse_host or "https://us.cloud.langfuse.com"
                os.environ["LANGFUSE_HOST"] = host_url
                os.environ["LANGFUSE_BASE_URL"] = host_url
                try:
                    from langfuse.langchain import CallbackHandler
                    return CallbackHandler()
                except (ImportError, TypeError):
                    from langfuse.callback import CallbackHandler
                    return CallbackHandler(
                        public_key=settings.langfuse_public_key,
                        secret_key=settings.langfuse_secret_key,
                        host=settings.langfuse_host
                    )
            except Exception as e:
                logger.error(f"Failed to initialize Langfuse callback handler: {e}")
    return None

def get_langfuse_metadata(user_id: str | None = None, session_id: str | None = None, tags: list[str] | None = None) -> dict:
    """
    Generates standard Langfuse metadata for LangChain RunnableConfig.
    Attaches user_id, session_id, and feature tags to traces according to Langfuse best practices.
    """
    meta = {}
    if user_id:
        meta["langfuse_user_id"] = str(user_id)
    if session_id:
        meta["langfuse_session_id"] = str(session_id)
    if tags:
        meta["langfuse_tags"] = tags
    else:
        meta["langfuse_tags"] = ["rag", "chat-stream"]
    return meta

def flush_langfuse() -> None:
    """
    Flushes queued Langfuse trace spans in the background queue.
    """
    try:
        from langfuse import get_client
        client = get_client()
        client.flush()
        logger.debug("Flushed Langfuse trace queue.")
    except Exception as e:
        logger.debug(f"Langfuse flush info: {e}")

def get_trace_callback_manager():
    """
    Returns a callback manager populated with default tracing hooks.
    """
    callbacks = []
    lf_callback = get_langfuse_callback()
    if lf_callback:
        callbacks.append(lf_callback)
    return CallbackManager(callbacks)
