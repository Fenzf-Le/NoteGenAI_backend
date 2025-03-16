from database.database import db
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from typing import Optional
from services.storage_service import (
    create_file, create_folder, update_file_content, move_item, 
    retrieve_files_and_folders, retrieve_by_id, move_to_trash, empty_trash, rename_item, recover_from_trash
)
from utils.security import get_current_user
from utils.response import create_response

router = APIRouter()

# File & Folder Management
@router.post("/create-file")
def create_new_file(user=Depends(get_current_user), folder_id: Optional[str] = None, name: str = "Untitled File"):
    try:
        file_data = create_file(str(user["_id"]), folder_id, name)
        file_data["_id"] = str(file_data["_id"])
        return create_response(200, "success", "File đã được tạo thành công", file_data)
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

@router.post("/create-folder")
def create_new_folder(user=Depends(get_current_user), name: str = "", parent_id: Optional[str] = None):
    try:
        folder_data = create_folder(str(user["_id"]), name, parent_id)
        folder_data["_id"] = str(folder_data["_id"])
        return create_response(200, "success", "Folder đã được tạo thành công", folder_data)
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

@router.put("/update-file-content")
def update_file(user=Depends(get_current_user), file_id: str = "", content_type: str = "", new_content: str = ""):
    try:
        new_file_content = update_file_content(str(user["_id"]), file_id, content_type, new_content)
        new_file_content["_id"] = str(new_file_content["_id"])
        return create_response(200, "success", "Nội dung file đã được cập nhật", new_file_content)
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

@router.put("/move-item")
def move_file_or_folder(user=Depends(get_current_user), item_id: Optional[str] = None, folder_id: Optional[str] = None, new_parent_id: str = ""):
    try:
        move_item(str(user["_id"]), item_id, folder_id, new_parent_id)
        return create_response(200, "success", "Di chuyển thành công")
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))
    
@router.put("/rename-item")
def rename_file_or_folder(user=Depends(get_current_user), item_id: Optional[str] = None, folder_id: Optional[str] = None, new_name: str = ""):
    """API đổi tên file hoặc folder."""
    try:
        new_item = rename_item(str(user["_id"]), item_id, folder_id, new_name)
        new_item["_id"] = str(new_item["_id"])
        return create_response(200, "success", "Đã đổi tên thành công",new_item)
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

@router.put("/recover-from-trash")
def delete_item(user=Depends(get_current_user), item_id: Optional[str] = None, folder_id: Optional[str] = None):
    """Di chuyển file hoặc folder vào thùng rác."""
    try:
        recover_from_trash(str(user["_id"]), item_id, folder_id)
        return create_response(200, "success", "Đã recover")
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

# Retrieval APIs
@router.get("/retrieve")
def get_all_items(user=Depends(get_current_user), in_trash: bool = False):
    try:
        items = retrieve_files_and_folders(str(user["_id"]), in_trash)
        return create_response(200, "success", "Lấy danh sách thành công", items)
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

@router.get("/retrieve-by-id")
def get_item_by_id(user=Depends(get_current_user), obj_id: str = "", is_file: bool = True):
    try:
        item = retrieve_by_id(str(user["_id"]), obj_id, is_file)
        if not item:
            raise HTTPException(status_code=404, detail="Không tìm thấy mục")
        return create_response(200, "success", "Lấy dữ liệu thành công", item)
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))
    
@router.delete("/move-to-trash")
def delete_item(user=Depends(get_current_user), item_id: Optional[str] = None, folder_id: Optional[str] = None):
    """Di chuyển file hoặc folder vào thùng rác."""
    try:
        move_to_trash(str(user["_id"]), item_id, folder_id)
        return create_response(200, "success", "Đã chuyển vào thùng rác")
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

@router.delete("/empty-trash")
def clear_trash(user=Depends(get_current_user)):
    """Xóa vĩnh viễn tất cả mục trong thùng rác."""
    try:
        empty_trash(str(user["_id"]))
        return create_response(200, "success", "Thùng rác đã được dọn sạch")
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))