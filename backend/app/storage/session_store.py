from app.models.session import PipelineSession

_sessions: dict[str, PipelineSession] = {}


def get_session(session_id: str) -> PipelineSession | None:
    return _sessions.get(session_id)


def save_session(session: PipelineSession) -> None:
    _sessions[session.session_id] = session


def delete_session(session_id: str) -> None:
    _sessions.pop(session_id, None)


def list_sessions() -> list[str]:
    return list(_sessions.keys())
