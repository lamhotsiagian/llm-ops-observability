import json
from collections.abc import AsyncGenerator, AsyncIterator
from uuid import UUID
from loguru import logger

from app.db.checkpointer import get_checkpointer
from fastapi import HTTPException
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from app.config import settings

from .langgraph_agent import build_retrival_graph, create_model
from .schemas import Message, PromptInput


async def simple_chat_stream(prompt_input: PromptInput) -> AsyncGenerator:
    model = create_model(model_name=prompt_input.model_name, streaming=True)
    from app.chat.tracing import get_langfuse_callback, get_langfuse_metadata, flush_langfuse
    lf_cb = get_langfuse_callback()
    meta = get_langfuse_metadata(tags=["rag-simple-chat"])
    config = RunnableConfig(callbacks=[lf_cb] if lf_cb else [], metadata=meta, run_name="simple-chat-stream")
    try:
        async for chunk in model.astream([HumanMessage(content=prompt_input.prompt)], config=config):
            if content := chunk.content:
                response = {"type": "llm_chunk", "content": str(content)}
                yield json.dumps(response) + "\n"
    finally:
        flush_langfuse()


async def chat_stream(thread_id: UUID, prompt_input: PromptInput, user_id: UUID) -> AsyncIterator:
    """
    Streams the agent's execution steps and final response with Langfuse tracing best practices.
    """
    # Intercept and route slash commands
    if prompt_input.prompt.strip().startswith("/"):
        async def cmd_stream():
            from app.course.routes import parse_slash_command, run_command_by_name
            from app.db.main import async_session
            from langchain_core.messages import AIMessage
            
            command_name, params = parse_slash_command(prompt_input.prompt)
            async with async_session() as session:
                res = await run_command_by_name(command_name, params, session, user_id)
            
            content = res.message
            if res.status == "needs_seed":
                content = f"⚠️ {res.message}\n\n*Suggested Command:* `/{res.suggested_command}` (Reason: {res.reason})"
                
            yield "messages", (AIMessage(content=content), None)
            
        return cmd_stream()

    from app.chat.tracing import get_langfuse_callback, get_langfuse_metadata, flush_langfuse
    lf_cb = get_langfuse_callback()
    meta = get_langfuse_metadata(user_id=user_id, session_id=thread_id, tags=["rag-chat", "langgraph-agent"])
    config = RunnableConfig(
        configurable={"thread_id": str(thread_id), "user_id": str(user_id)},
        callbacks=[lf_cb] if lf_cb else [],
        metadata=meta,
        run_name="rag-chat-stream-agent"
    )
    checkpointer = await get_checkpointer()
    graph = build_retrival_graph(checkpointer, prompt_input.model_name)

    async def stream():
        try:
            async for chunk_type, val in graph.astream(
                input={"messages": [HumanMessage(content=prompt_input.prompt)], "retry_count": 0},
                config=config,
                stream_mode=["updates", "messages"],
            ):
                yield chunk_type, val
        finally:
            flush_langfuse()

    return stream()


async def get_chat_history(thread_id: UUID, user_id: UUID) -> list[Message]:
    config = RunnableConfig(configurable={"thread_id": str(thread_id), "user_id": str(user_id)})
    checkpointer = await get_checkpointer()
    checkpoint = await checkpointer.aget(config)

    if checkpoint is None:
        raise HTTPException(status_code=404, detail="Chat history not found")

    all_messages = checkpoint.get("channel_values", {}).get("messages", [])
    messages = [
        Message(role=message.type, content=message.content)
        for message in all_messages
        if message.content and message.type in ["human", "ai"]
    ]

    return messages


async def resume_chat_stream(thread_id: UUID, approved: bool, user_id: UUID) -> AsyncGenerator:
    """
    Resumes an interrupted graph execution.
    """
    action = "approved" if approved else "cancelled"
    response = {"type": "llm_chunk", "content": f"Execution {action}."}
    yield json.dumps(response) + "\n"
