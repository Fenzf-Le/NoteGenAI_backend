from fastapi import APIRouter, Depends, HTTPException
from services.storage_service import (
    save_file, get_files_by_user, move_file_to_trash, delete_file_permanently, 
    create_folder, rename_folder, rename_file, move_folder_to_trash, delete_folder_permanently,
    clean_old_trash
)
from utils.security import get_current_user
from utils.response import create_response

router = APIRouter()

@router.post("/save-file")
def save_text_file(user=Depends(get_current_user), folder_id: str = None, name: str = "", content: str = "", file_type: str = "original"):
    try:
        save_file(user["_id"], folder_id, name, content, file_type)
        return create_response(200, "success", "File đã được lưu thành công")
    except Exception as e:
        return create_response(500, "error", str(e))

@router.get("/get-files")
def get_files(user=Depends(get_current_user)):
    files = get_files_by_user(user["_id"])
    return create_response(200, "success", "Lấy danh sách file thành công", files)


@router.delete("/delete-file")
def delete_file(user=Depends(get_current_user), item_id: str = ""):
    try:
        move_file_to_trash(user["_id"], item_id)
        return create_response(200, "success", "File đã được chuyển vào thùng rác")
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))

@router.delete("/delete-file-permanent")
def delete_file_perm(user=Depends(get_current_user), item_id: str = ""):
    try:
        delete_file_permanently(user["_id"], item_id)
        return create_response(200, "success", "File đã bị xóa vĩnh viễn")
    except Exception as e:
        return create_response(500, "error", str(e))

@router.post("/create-folder")
def create_new_folder(user=Depends(get_current_user), name: str = "", parent_id: str = None):
    folder = create_folder(user["_id"], name, parent_id)
    if not folder:
        return create_response(500, "error", "Có lỗi xảy ra khi tạo folder")
    else:
        return create_response(200, "success", "Folder đã được tạo", folder)

@router.put("/rename-folder")
def rename_existing_folder(user=Depends(get_current_user), folder_id: str = "", new_name: str = ""):
    try:
        rename_folder(user["_id"], folder_id, new_name)
        return create_response(200, "success", "Folder đã được đổi tên")
    except Exception as e:
        return create_response(500, "error", str(e))

@router.put("/rename-file")
def rename_existing_file(user=Depends(get_current_user), item_id: str = "", new_name: str = ""):
    try:
        rename_file(user["_id"], item_id, new_name)
        return create_response(200, "success", "File đã được đổi tên")
    except Exception as e:
        return create_response(500, "error", str(e))
    
@router.delete("/delete-folder")
def delete_folder(user=Depends(get_current_user), folder_id: str = ""):
    try:
        move_folder_to_trash(user["_id"], folder_id)
        return create_response(200, "success", "Folder đã được chuyển vào thùng rác")
    except HTTPException as e:
        return create_response(e.status_code, "error", e.detail)
    except Exception as e:
        return create_response(500, "error", str(e))
    
@router.delete("/delete-folder-permanent")
def delete_folder_perm(user=Depends(get_current_user), folder_id: str = ""):
    try:
        delete_folder_permanently(user["_id"], folder_id)
        return create_response(200, "success", "Folder đã bị xóa vĩnh viễn")
    except Exception as e:
        return create_response(500, "error", str(e))

@router.get("/get-trash")
def get_trash(user=Depends(get_current_user)):
    files = get_files_by_user(user["_id"], is_deleted=True)
    return create_response(200, "success", "Lấy danh sách file trong thùng rác thành công", files)
    
@router.delete("/clean-trash")
def clean_trash():
    try:
        deleted_count = clean_old_trash()
        return create_response(200, "success", f"Đã xóa {deleted_count} mục khỏi thùng rác sau 30 ngày")
    except Exception as e:
        return create_response(500, "error", str(e))