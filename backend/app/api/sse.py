import json

from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse

from app.orchestrator.event_bus import event_bus
from app.storage.session_store import get_session

router = APIRouter()


@router.get("/stream/{session_id}")
async def stream_events(session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    async def event_generator():
        async for event in event_bus.subscribe(session_id):
            yield {
                "event": event["type"],
                "data": json.dumps(event["data"]),
            }

    return EventSourceResponse(event_generator())
