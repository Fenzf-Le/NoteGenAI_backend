from fastapi import APIRouter, HTTPException
from typing import Literal
from services.ai_service import generate_response

router = APIRouter()

@router.post("/gemini")
def ai_gemini(task: Literal["summarize", "note"], text: str):
    if task not in ["summarize", "note"]:
        raise HTTPException(status_code=400, detail="Invalid task. Choose 'summarize' or 'note'")
    task_prompt = "Provide a concise summary of the paragraph." if task == "summarize" else "List important topics and key sentences."
    result = generate_response(task_prompt, text)
    return {"task": task, "result": result}