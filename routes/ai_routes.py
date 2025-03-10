from fastapi import APIRouter, Depends
from services.ai_service import generate_response
from utils.security import get_current_user
from utils.response import create_response
from services.storage_service import create_file, update_file_content

router = APIRouter()

@router.post("/gemini")
def ai_gemini(text: str, user: dict = Depends(get_current_user)):
    """Chỉ tài khoản đã xác minh mới được sử dụng Gemini bot."""
    if not user.get("confirmation", False):
        return create_response(
            status_code=403,
            status_text="error",
            message="Bạn cần xác nhận email để sử dụng AI"
        )
    
    user_id = str(user["_id"])
    # Tạo file gốc
    file_data = create_file(user_id=user_id, folder_id=None, name="AI Processed File")
    file_id = str(file_data["_id"])
    
    # Xử lý AI
    summarize_prompt = "Provide a summary of the paragraph in 100-150 words, covering all key points."
    note_prompt = "Listing important topics and ideas, following this template:\n - Topic 1:\n - Idea 1: (Keyword: ..., Summary: ...)\n - Idea 2: ..."
    
    summarize_result = generate_response(summarize_prompt, text)
    note_result = generate_response(note_prompt, text)
    
    # Cập nhật nội dung vào file
    update_file_content(user_id=user_id, file_id=file_id, content_type="original", new_content=text)
    update_file_content(user_id=user_id, file_id=file_id, content_type="summarize", new_content=summarize_result)
    update_file_content(user_id=user_id, file_id=file_id, content_type="note", new_content=note_result)
    
    # Truy xuất file sau khi cập nhật
    updated_file = {
        "_id": file_id,
        "user_id": user_id,
        "folder_id": str(file_data["folder_id"]),
        "name": file_data["name"],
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
