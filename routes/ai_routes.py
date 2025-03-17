from fastapi import APIRouter, Depends
from services.ai_service import generate_response
from utils.security import get_current_user
from utils.response import create_response
from services.storage_service import create_file, update_file_content, retrieve_by_id
from typing import Optional

router = APIRouter()

@router.post("/gemini")
def ai_gemini(text: Optional[str] = None, user: dict = Depends(get_current_user), file_id: Optional[str] = None):
    """Xử lý văn bản với Gemini bot và cập nhật vào file tương ứng."""
    if not user.get("confirmation", False):
        return create_response(
            status_code=403,
            status_text="error",
            message="Bạn cần xác nhận email để sử dụng AI"
        )

    user_id = str(user["_id"])

    if file_id:
        # Nếu file_id đã tồn tại, chỉ cập nhật nội dung
        file = retrieve_by_id(user_id=user_id, obj_id=file_id, is_file=True)
        if not file:
            return create_response(
                status_code=404,
                status_text="error",
                message="File không tồn tại"
            )
        text = file["content"]["original"]
        if not text:
            return create_response(
                status_code=400,
                status_text="error",
                message="Thiếu thông tin văn bản cần xử lý"
            )
    else:
        # Nếu file_id không có hoặc chưa tồn tại, tạo file mới
        file_data = create_file(user_id=user_id, folder_id=None, name="AI Processed File")
        file_id = str(file_data["_id"])  # Lấy file_id mới

    # Xử lý AI
    summarize_prompt = "Provide a summary of the paragraph in 100-150 words, covering all key points."
    note_prompt = "Listing important topics and ideas, following this template:\n - Topic 1:\n - Idea 1: (Keyword: ..., Summary: ...)\n - Idea 2: ..."

    summarize_result = generate_response(summarize_prompt, text)
    note_result = generate_response(note_prompt, text)

    # Cập nhật nội dung vào file (dù là file mới hay cũ)
    update_file_content(user_id=user_id, file_id=file_id, content_type="original", new_content=text)
    update_file_content(user_id=user_id, file_id=file_id, content_type="summarize", new_content=summarize_result)
    update_file_content(user_id=user_id, file_id=file_id, content_type="note", new_content=note_result)

    # Trả về thông tin file đã cập nhật
    updated_file = {
        "_id": file_id,
        "user_id": user_id,
        "name": "AI Processed File",
        "content": {
            "original": text,
            "summarize": summarize_result,
            "note": note_result
        }
    }

    return create_response(
        status_code=200,
        status_text="success",
        message="Yêu cầu AI xử lý thành công",
        data=updated_file
    )
