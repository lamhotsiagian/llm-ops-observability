import os
from langchain_core.tracers.context import tracing_enabled_var
from langchain_core.callbacks.manager import CallbackManager
from langsmith import Client

def configure_tracing(project_name: str = "Memory-RAG-Agent") -> None:
    """
    Enables environment-level LangSmith tracing for all LangChain/LangGraph calls.
    """
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_PROJECT"] = project_name
    # Ensure client connection works
    try:
        client = Client()
        print(f"LangSmith tracing configured for project: {project_name}")
    except Exception as e:
        print(f"Failed to configure LangSmith: {e}")

def get_langfuse_callback():
    """
    Returns the Langfuse CallbackHandler if configured, else None.
    """
    from app.config import settings
    if settings.langfuse_public_key and settings.langfuse_secret_key:
        if "mock-key" not in settings.langfuse_public_key and settings.langfuse_public_key != "":
            try:
                from langfuse.callback import CallbackHandler
                return CallbackHandler(
                    public_key=settings.langfuse_public_key,
                    secret_key=settings.langfuse_secret_key,
                    host=settings.langfuse_host
                )
            except Exception as e:
                print(f"Failed to initialize Langfuse callback handler: {e}")
    return None

def get_trace_callback_manager():
    """
    Returns a callback manager populated with default tracing hooks.
    """
    callbacks = []
    lf_callback = get_langfuse_callback()
    if lf_callback:
        callbacks.append(lf_callback)
    return CallbackManager(callbacks)
