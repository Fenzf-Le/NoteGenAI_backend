from fastapi import APIRouter, HTTPException, Depends
from typing import Literal
from services.ai_service import generate_response
from database.database import db
from utils.security import get_current_user
from utils.response import create_response

router = APIRouter()

@router.post("/gemini")
def ai_gemini(
    task: Literal["summarize", "note"], 
    text: str, 
    user: dict = Depends(get_current_user)
):
    """Chỉ tài khoản đã xác minh mới được sử dụng Gemini bot"""
    db_user = db.users.find_one({"email": user["email"]})
    if not db_user.get("confirmation", False):
        return create_response(
            status_code=403,
            status_text="error",
            message="Bạn cần xác nhận email để sử dụng AI"
        )

    if task not in ["summarize", "note"]:
        return create_response(
            status_code=400,
            status_text="error",
            message="Nhiệm vụ không hợp lệ"
        )

    task_prompt = (
        "Provide a summary of the paragraph that can give me an overrall for the topics, what the paragraph says, not too short and contain every important things and ideas." if task == "summarize"
        else "Listing every importance topics and ideas in paragraph following by the template: \n - Topic 1:\n - Idea 1: (Keyword: ..., summary sentences: ...)\n - Idea 2: (Keyword: ..., summary sentences: ...)\n - Topic 2:\n - ..."
    )
    result = generate_response(task_prompt, text)

    return create_response(
        status_code=200,
        status_text="success",
        message="Yêu cầu AI xử lý thành công",
        data={"task": task_prompt, "result": result}
    )
