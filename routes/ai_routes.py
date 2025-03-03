from fastapi import APIRouter, Depends
from typing import Literal
from services.ai_service import generate_response
from utils.security import get_current_user
from utils.response import create_response
from services.storage_service import save_file

router = APIRouter()

@router.post("/gemini")
def ai_gemini(
    task: Literal["summarize", "note"], 
    text: str, 
    user: dict = Depends(get_current_user)
):
    """Chỉ tài khoản đã xác minh mới được sử dụng Gemini bot"""
    if not user.get("confirmation", False):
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

    # Lưu bản gốc vào Storage
    save_file(user_id=user["_id"], folder_id=None, name="Original Text", content=text, file_type="original")

    # Xử lý AI
    task_prompt = (
        "Provide a summary of the paragraph in 100-150 words, covering all key points." if task == "summarize"
        else "Listing important topics and ideas, following this template:\n - Topic 1:\n - Idea 1: (Keyword: ..., Summary: ...)\n - Idea 2: ..."
    )
    result = generate_response(task_prompt, text)

    # Lưu kết quả AI
    category = "summary" if task == "summarize" else "noting"
    save_file(user_id=user["_id"], folder_id=None, name=f"{task.capitalize()} Result", content=result, file_type=category)

    return create_response(
        status_code=200,
        status_text="success",
        message="Yêu cầu AI xử lý thành công",
        data={"task": task, "result": result}
    )
