from fastapi import APIRouter, HTTPException

from app.models.schemas import StepApprovalRequest
from app.models.session import INTERVENTION_STEPS
from app.storage.session_store import get_session

router = APIRouter()


@router.post("/steps/{session_id}/{step}/approve")
async def approve_step(session_id: str, step: str, req: StepApprovalRequest):
    session = get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    if step not in INTERVENTION_STEPS:
        raise HTTPException(400, f"Step '{step}' does not require approval")

    session.user_choices[step] = req.choices
    session.approval_events[step].set()

    return {"status": "approved", "step": step}
