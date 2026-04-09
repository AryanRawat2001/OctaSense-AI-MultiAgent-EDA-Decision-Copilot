import asyncio
import base64
import threading

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.models.schemas import PipelineStartRequest, PipelineStatusResponse
from app.models.session import STEP_LABELS
from app.storage.session_store import get_session
from app.orchestrator.pipeline import PipelineOrchestrator
from app.tools.excel_report import generate_excel_report

router = APIRouter()


def _run_pipeline_in_thread(session):
    """Run the async pipeline in a new event loop on a separate thread."""
    import traceback, os
    debug_path = os.path.join(os.path.dirname(__file__), "..", "..", "debug.log")
    with open(debug_path, "w") as f:
        f.write(f"Thread started for session {session.session_id}\n")
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        orchestrator = PipelineOrchestrator()
        loop.run_until_complete(orchestrator.run(session))
        with open(debug_path, "a") as f:
            f.write("Pipeline completed\n")
            for s, st in session.step_status.items():
                f.write(f"  {s}: {st}\n")
    except Exception:
        with open(debug_path, "a") as f:
            f.write(f"Pipeline error:\n{traceback.format_exc()}\n")
    finally:
        loop.close()


@router.post("/pipeline/start")
async def start_pipeline(req: PipelineStartRequest):
    session = get_session(req.session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    if req.target_column:
        session.target_column = req.target_column

    # Run in a separate thread with its own event loop
    # so the synchronous Anthropic client doesn't block FastAPI
    thread = threading.Thread(target=_run_pipeline_in_thread, args=(session,), daemon=True)
    thread.start()

    return {"status": "started", "session_id": req.session_id}


@router.get("/pipeline/status/{session_id}", response_model=PipelineStatusResponse)
async def pipeline_status(session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    return PipelineStatusResponse(
        session_id=session.session_id,
        current_step=session.current_step,
        steps=session.step_status,
    )


@router.get("/pipeline/results/{session_id}/{step}")
async def get_step_results(session_id: str, step: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    if step not in session.step_results:
        raise HTTPException(404, f"No results for step '{step}'")

    return {
        "step": step,
        "label": STEP_LABELS.get(step, step),
        "status": session.step_status.get(step, "unknown"),
        "results": session.step_results[step],
    }


@router.get("/pipeline/report/{session_id}")
async def download_report(session_id: str):
    """Download the analysis report as an Excel file."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    context = {
        "dataframe": session.dataframe,
        "filename": session.filename,
        "target_column": session.target_column,
    }

    excel_b64 = generate_excel_report(context, session.step_results)
    excel_bytes = base64.b64decode(excel_b64)

    report_name = session.filename.replace(".csv", "").replace(".xlsx", "")
    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{report_name}_report.xlsx"'},
    )
