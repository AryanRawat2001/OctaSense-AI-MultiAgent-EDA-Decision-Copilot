"""Chat API — conversational Q&A over pipeline results."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from anthropic import AnthropicBedrock

from app.config import settings
from app.storage.session_store import get_session

router = APIRouter()

# Store chat history per session
_chat_histories: dict[str, list[dict]] = {}


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str


def _build_context_summary(session) -> str:
    """Build a concise context from all pipeline results for the chatbot."""
    parts = [f"Dataset: {session.filename} ({session.dataframe.shape[0]} rows x {session.dataframe.shape[1]} columns)"]

    if session.target_column:
        parts.append(f"Target column: {session.target_column}")

    parts.append(f"Columns: {', '.join(session.dataframe.columns.tolist())}")

    for step_name, result in session.step_results.items():
        if not isinstance(result, dict):
            continue
        summary = result.get("summary", "")
        if summary:
            parts.append(f"\n--- {step_name} ---\n{summary[:800]}")

        # Include structured findings
        if step_name == "insights" and result.get("insights"):
            for ins in result["insights"][:5]:
                parts.append(f"Insight: {ins.get('title', '')} — {ins.get('description', '')[:150]}")

        if step_name == "business_interpreter":
            if result.get("executive_summary"):
                parts.append(f"Executive Summary: {result['executive_summary'][:500]}")
            for f in result.get("key_findings", [])[:5]:
                parts.append(f"Finding: {f.get('finding', '')} | Impact: {f.get('business_impact', '')[:100]}")

        if step_name == "model_recommender" and result.get("recommendations"):
            for r in result["recommendations"][:3]:
                parts.append(f"Model: #{r.get('rank')} {r.get('model_name', '')} — {r.get('reasoning', '')[:100]}")

        if step_name == "anomaly_detection" and result.get("anomalies"):
            for a in result["anomalies"][:3]:
                parts.append(f"Anomaly: {a.get('title', '')} [{a.get('severity', '')}] — {a.get('description', '')[:100]}")

    return "\n".join(parts)


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session = get_session(req.session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    # Check pipeline has results
    completed = [s for s, st in session.step_status.items() if st == "completed"]
    if not completed:
        raise HTTPException(400, "Pipeline hasn't completed any steps yet")

    # Build context on first message
    context_summary = _build_context_summary(session)

    # Get or create chat history
    if req.session_id not in _chat_histories:
        _chat_histories[req.session_id] = []

    history = _chat_histories[req.session_id]

    # Add user message
    history.append({"role": "user", "content": req.message})

    # Keep history manageable (last 10 exchanges)
    if len(history) > 20:
        history = history[-20:]
        _chat_histories[req.session_id] = history

    system_prompt = (
        "You are OctaSense AI — a data analysis assistant by Bristol Myers Squibb. "
        "Answer questions about the analyzed dataset using the findings below.\n\n"
        "RULES:\n"
        "- Be SHORT. 2-3 sentences for simple questions. Max 100 words unless asked for detail.\n"
        "- For 'who are you' type questions: just say 'I'm OctaSense AI, your data analysis assistant. Ask me anything about your dataset.' ONE sentence.\n"
        "- Reference specific numbers from the analysis.\n"
        "- If not covered in the data, say so.\n\n"
        f"=== DATA ===\n{context_summary}"
    )

    try:
        client = AnthropicBedrock(aws_region=settings.aws_region)
        response = client.messages.create(
            model=settings.claude_model_quality,
            max_tokens=1024,
            system=system_prompt,
            messages=history,
        )

        reply = ""
        for block in response.content:
            if block.type == "text":
                reply += block.text
        if not reply:
            reply = "I couldn't generate a response."

        # Add assistant reply to history
        history.append({"role": "assistant", "content": reply})

        return ChatResponse(reply=reply)

    except Exception as e:
        raise HTTPException(500, f"Chat error: {str(e)}")
