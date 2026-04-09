"""Thread-safe event bus supporting pub/sub for SSE streaming.

The pipeline runs in a separate thread while SSE subscribers run on
FastAPI's main async event loop. This bus bridges the two using
thread-safe queues and asyncio loop callbacks.
"""

from __future__ import annotations

import asyncio
import logging
import queue
import threading
from typing import Any, AsyncGenerator

logger = logging.getLogger(__name__)


class EventBus:
    """Thread-safe pub/sub event bus.

    Uses stdlib queue.Queue (thread-safe) instead of asyncio.Queue so
    that emitters from any thread can push events, while async
    subscribers poll from the main event loop.
    """

    def __init__(self) -> None:
        self._subscribers: dict[str, list[queue.Queue]] = {}
        self._lock = threading.Lock()

    async def emit(
        self,
        session_id: str,
        event_type: str,
        data: dict[str, Any] | None = None,
    ) -> None:
        """Push an event to every subscriber of *session_id*. Thread-safe."""
        event = {"type": event_type, "data": data or {}}
        with self._lock:
            queues = list(self._subscribers.get(session_id, []))
        for q in queues:
            try:
                q.put_nowait(event)
            except queue.Full:
                logger.warning("Queue full for session %s, dropping %s", session_id, event_type)

    async def subscribe(
        self,
        session_id: str,
    ) -> AsyncGenerator[dict[str, Any], None]:
        """Async generator that yields events for *session_id*.

        Polls a thread-safe queue from the async event loop.
        """
        q: queue.Queue = queue.Queue(maxsize=512)
        with self._lock:
            self._subscribers.setdefault(session_id, []).append(q)
        try:
            while True:
                # Poll the thread-safe queue without blocking the event loop
                try:
                    event = q.get_nowait()
                except queue.Empty:
                    await asyncio.sleep(0.1)
                    continue

                if event is None:
                    break
                yield event
        finally:
            with self._lock:
                queues = self._subscribers.get(session_id, [])
                try:
                    queues.remove(q)
                except ValueError:
                    pass
                if not queues:
                    self._subscribers.pop(session_id, None)

    async def cleanup(self, session_id: str) -> None:
        with self._lock:
            queues = self._subscribers.pop(session_id, [])
        for q in queues:
            try:
                q.put_nowait(None)
            except queue.Full:
                pass


event_bus = EventBus()
