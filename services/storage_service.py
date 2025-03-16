from database.database import db
from datetime import datetime, timedelta
from fastapi import HTTPException
from bson import ObjectId
from typing import Optional
from models.item_model import Item
from models.folder_model import Folder
from models.trash_bin_model import TrashBin
import re

# services/storage_service.py
def create_file(user_id: str, folder_id: Optional[str], name: str):
    """Tạo file với nội dung trống."""
    if folder_id is None:
        folder_id = get_main_folder_id(user_id)
    name = check_duplicate_name(user_id, folder_id, name)
    file_data = Item(user_id=user_id, folder_id=folder_id, name=name, content={"original": "", "summarize": "", "note": ""}).dict()
    db.items.insert_one(file_data)
    return file_data

def create_folder(user_id: str, name: str, parent_id: Optional[str] = None):
    """Tạo folder mới, nếu không có parent_id thì nằm trong 'Main Folder'."""
    if parent_id is None:
        parent_id = get_main_folder_id(user_id)
    check_duplicate_name(user_id, parent_id, name)
    folder_data = Folder(user_id=user_id, name=name, parent_id=parent_id).dict()
    db.folders.insert_one(folder_data)
    return folder_data

def update_file_content(user_id: str, file_id: str, content_type: str, new_content: str):
    """Cập nhật nội dung của file theo từng phần: original, summarize, note."""
    if content_type not in ["original", "summarize", "note"]:
        raise HTTPException(status_code=400, detail="Loại nội dung không hợp lệ")
    update_query = {f"content.{content_type}": new_content, "updated_at": datetime.utcnow()}
    result = db.items.update_one({"_id": ObjectId(file_id), "user_id": user_id}, {"$set": update_query})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="File không tồn tại")
    return db.items.find_one({"_id": ObjectId(file_id), "user_id": user_id})
    
def rename_item(user_id: str, item_id: Optional[str] = None, folder_id: Optional[str] = None, new_name: str = ""):
    """Đổi tên file hoặc folder, đảm bảo tên mới không bị trùng."""
    if not new_name:
        raise HTTPException(status_code=400, detail="Tên mới không được để trống")

    if item_id:
        collection = db.items
        query = {"_id": ObjectId(item_id), "user_id": user_id, "is_deleted": False}
        parent_field = "folder_id"
    elif folder_id:
        collection = db.folders
        query = {"_id": ObjectId(folder_id), "user_id": user_id, "is_deleted": False}
        parent_field = "parent_id"
    else:
        raise HTTPException(status_code=400, detail="Phải cung cấp item_id hoặc folder_id")

    existing_item = collection.find_one(query)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Không tìm thấy mục cần đổi tên")

    # Lấy folder cha của item
    parent_id = existing_item.get(parent_field, None)

    # Kiểm tra trùng tên và sửa lại nếu cần
    unique_name = check_duplicate_name(user_id, parent_id, new_name)

    result = collection.update_one(query, {"$set": {"name": unique_name, "updated_at": datetime.utcnow()}})
    if result.matched_count == 0:
        raise HTTPException(status_code=500, detail="Không thể đổi tên")

    return collection.find_one(query)


def move_item(user_id: str, item_id: Optional[str] = None, folder_id: Optional[str] = None, new_parent_id: str = None):
    """Di chuyển file hoặc folder đến một thư mục khác."""
    if item_id:
        result = db.items.update_one({"_id": ObjectId(item_id), "user_id": user_id}, {"$set": {"folder_id": new_parent_id}})
    elif folder_id:
        result = db.folders.update_one({"_id": ObjectId(folder_id), "user_id": user_id}, {"$set": {"parent_id": new_parent_id}})
    else:
        raise HTTPException(status_code=400, detail="Phải cung cấp item_id hoặc folder_id")
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Không tìm thấy mục cần di chuyển")

def check_duplicate_name(user_id: str, folder_id: str, name: str):
    """Kiểm tra trùng tên trong cùng một folder và tạo tên mới với số thứ tự nếu trùng."""
    base_name = name
    count = 1

    # Kiểm tra nếu tên đã có số thứ tự (ví dụ: "Tên(3)"), tách phần số ra
    match = re.match(r"^(.*)\((\d+)\)$", name)
    if match:
        base_name = match.group(1).strip()  # Lấy phần tên gốc
        count = int(match.group(2)) + 1     # Lấy số hiện tại +1

    while True:
        existing_file = db.items.find_one({"user_id": user_id, "folder_id": folder_id, "name": name, "is_deleted": False})
        existing_folder = db.folders.find_one({"user_id": user_id, "parent_id": folder_id, "name": name, "is_deleted": False})

        if not existing_file and not existing_folder:
            return name  # Nếu không trùng, trả về tên này
        
        # Nếu trùng, tăng số thứ tự lên
        name = f"{base_name}({count})"
        count += 1

def get_main_folder_id(user_id: str):
    """Trả về ID của Main Folder cho user."""
    folder = db.folders.find_one({"user_id": user_id, "name": "Main", "parent_id": None})
    if not folder:
        folder = db.folders.insert_one(Folder(user_id=user_id, name="Main", parent_id=None).dict())
        print(folder)
    return str(folder["_id"])

def retrieve_files_and_folders(user_id: str, in_trash: bool = False):
    """Truy xuất tất cả file và folder chưa bị xóa hoặc đã vào thùng rác."""
    query = {"user_id": user_id, "is_deleted": in_trash}
    files = list(db.items.find(query))
    folders = list(db.folders.find(query))

    # return [{"_id": str(f["_id"]), **f} for f in files + folders]
    result = []
    
    for f in files:
        f["_id"] = str(f["_id"])
        f["type"] = "file"
        result.append(f)

    for f in folders:
        f["_id"] = str(f["_id"])
        f["type"] = "folder"
        result.append(f)

    return result


def retrieve_by_id(user_id: str, obj_id: str, is_file: bool = True):
    """Truy xuất file hoặc folder theo ID."""
    collection = db.items if is_file else db.folders
    obj = collection.find_one({"_id": ObjectId(obj_id), "user_id": user_id, "is_deleted": False})
    if obj:
        obj["_id"] = str(obj["_id"])
    return obj

def move_to_trash(user_id: str, item_id: Optional[str] = None, folder_id: Optional[str] = None):
    """Di chuyển file hoặc folder vào thùng rác."""
    if item_id:
        result = db.items.update_one(
            {"_id": ObjectId(item_id), "user_id": user_id},
            {"$set": {"is_deleted": True, "deleted_at": datetime.utcnow()}}
        )
    elif folder_id:
        result = db.folders.update_one(
            {"_id": ObjectId(folder_id), "user_id": user_id},
            {"$set": {"is_deleted": True, "deleted_at": datetime.utcnow()}}
        )
        # Di chuyển tất cả các file trong folder vào thùng rác
        db.items.update_many(
            {"folder_id": folder_id, "user_id": user_id},
            {"$set": {"is_deleted": True, "deleted_at": datetime.utcnow()}}
        )
    else:
        raise HTTPException(status_code=400, detail="Phải cung cấp item_id hoặc folder_id")

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Không tìm thấy mục cần xóa")

def recover_from_trash(user_id: str, item_id: Optional[str] = None, folder_id: Optional[str] = None):
    """Di chuyển file hoặc folder vào thùng rác."""
    if item_id:
        result = db.items.update_one(
            {"_id": ObjectId(item_id), "user_id": user_id},
            {"$set": {"is_deleted": False, "deleted_at": datetime.utcnow()}}
        )
    elif folder_id:
        result = db.folders.update_one(
            {"_id": ObjectId(folder_id), "user_id": user_id},
            {"$set": {"is_deleted": False, "deleted_at": datetime.utcnow()}}
        )
        # Di chuyển tất cả các file trong folder vào thùng rác
        db.items.update_many(
            {"folder_id": folder_id, "user_id": user_id},
            {"$set": {"is_deleted": False, "deleted_at": datetime.utcnow()}}
        )
    else:
        raise HTTPException(status_code=400, detail="Phải cung cấp item_id hoặc folder_id")

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Không tìm thấy mục")

def empty_trash(user_id: str):
    """Xóa vĩnh viễn tất cả các mục trong thùng rác của user."""
    db.items.delete_many({"user_id": user_id, "is_deleted": True})
    db.folders.delete_many({"user_id": user_id, "is_deleted": True})

