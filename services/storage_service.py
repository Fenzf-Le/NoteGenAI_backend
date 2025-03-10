from database.database import db
from models.trash_bin_model import TrashBin
from datetime import datetime, timedelta
from fastapi import HTTPException
from bson import ObjectId

def save_file(user_id: str, folder_id: str, name: str, content: str, file_type: str):
    """Lưu file vào storage"""
    file_data = {
        "user_id": user_id,
        "folder_id": folder_id,
        "name": name,
        "content": content,
        "type": file_type,
        "created_at": datetime.utcnow().isoformat()
    }
    db.items.insert_one(file_data)

def get_files_by_user(user_id: str):
    """Lấy danh sách file của user"""
    files = list(db.items.find({"user_id": user_id, "is_deleted": {"$ne": True}}))
    for file in files:
        file["_id"] = str(file["_id"])  # Chuyển ObjectId thành string trước khi trả về
        file["user_id"] = str(file["user_id"])
        file["folder_id"] = str(file["folder_id"]) if file.get("folder_id") else None
    return files

def get_folders_by_user(user_id: str):
    """Lấy danh sách folder của user và các file trong mỗi folder"""
    folders = list(db.folders.find({"user_id": user_id, "is_deleted": {"$ne": True}}))
    
    for folder in folders:
        folder["_id"] = str(folder["_id"])
        folder["user_id"] = str(folder["user_id"])
        folder["parent_id"] = str(folder["parent_id"]) if folder.get("parent_id") else None
        
        items = list(db.items.find({"folder_id": folder["_id"], "is_deleted": {"$ne": True}}))
        for item in items:
            item["_id"] = str(item["_id"])
            item["user_id"] = str(item["user_id"])
            item["folder_id"] = str(item["folder_id"]) if item.get("folder_id") else None
        folder["items"] = items
    return folders

def get_file_by_id(user_id: str, item_id: str):
    """Lấy file theo id"""
    file = db.items.find_one({"_id": ObjectId(item_id), "user_id": user_id, "is_deleted": {"$ne": True}})
    if file:
        file["_id"] = str(file["_id"])
    return file

def get_folder_by_id(user_id: str, folder_id: str):
    """Lấy folder theo id"""
    folder = db.folders.find_one({"_id": ObjectId(folder_id), "user_id": user_id, "is_deleted": {"$ne": True}})
    if folder:
        folder["_id"] = str(folder["_id"])
    return folder


def move_file_to_trash(user_id: str, item_id: str):
    """Chuyển file vào thùng rác (nếu chưa có)"""
    file = db.items.find_one({"_id": ObjectId(item_id), "user_id": user_id})
    if not file:
        raise HTTPException(status_code=404, detail="File không tồn tại")

    # Kiểm tra xem file đã có trong trash_bin chưa
    existing = db.trash_bin.find_one({"user_id": user_id, "item_id": item_id})
    if existing:
        raise HTTPException(status_code=400, detail="File đã có sẵn trong thùng rác")

    # Chuyển file vào trash_bin
    db.trash_bin.insert_one({
        "user_id": user_id,
        "item_id": item_id,
        "deleted_at": datetime.utcnow()
    })
    db.items.update_one({"_id": ObjectId(item_id)}, {"$set": {"is_deleted": True}})



def delete_file_permanently(user_id: str, item_id: str):
    """Xóa vĩnh viễn file"""
    db.items.delete_one({"_id": item_id, "user_id": user_id})
    db.trash_bin.delete_one({"user_id": user_id, "item_id": item_id})

def create_folder(user_id: str, name: str, parent_id: str = None):
    """Tạo folder mới"""
    folder_data = {
        "user_id": user_id,
        "name": name,
        "parent_id": parent_id,
        "created_at": datetime.utcnow().isoformat()
    }
    db.folders.insert_one(folder_data)
    for folder in folder_data:
        folder_data["_id"] = str(folder_data["_id"])
        folder_data["user_id"] = str(folder_data["user_id"])
        folder_data["parent_id"] = str(folder_data["parent_id"]) if folder_data.get("parent_id") else None
    return folder_data

# def rename_folder(user_id: str, folder_id: str, new_name: str):
#     """Đổi tên folder"""
#     folder = db.folders.find_one({"_id": folder_id, "user_id": user_id})
#     if not folder:
#         raise HTTPException(status_code=404, detail="Folder không tồn tại")
    
#     db.folders.update_one({"_id": folder_id}, {"$set": {"name": new_name}})

def rename_folder(user_id: str, folder_id: str, new_name: str):
    """Đổi tên folder"""
    try:
        folder = db.folders.find_one({"_id": ObjectId(folder_id), "user_id": user_id})
        if not folder:
            raise HTTPException(status_code=404, detail="Folder không tồn tại")

        db.folders.update_one({"_id": ObjectId(folder_id)}, {"$set": {"name": new_name}})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 


def rename_file(user_id: str, item_id: str, new_name: str):
    """Đổi tên file"""
    file = db.items.find_one({"_id": item_id, "user_id": user_id})
    if not file:
        raise HTTPException(status_code=404, detail="File không tồn tại")
    
    db.items.update_one({"_id": item_id}, {"$set": {"name": new_name}})

def update_file_content(user_id: str, item_id: str, new_content: str):
    """Cập nhật nội dung file"""
    file = db.items.find_one({"_id": ObjectId(item_id), "user_id": user_id, "is_deleted": {"$ne": True}})
    if not file:
        raise HTTPException(status_code=404, detail="File không tồn tại hoặc đã bị xóa")
    
    db.items.update_one(
        {"_id": ObjectId(item_id)},
        {"$set": {"content": new_content, "updated_at": datetime.utcnow()}}
    )

def move_folder_to_trash(user_id: str, folder_id: str):
    """Chuyển folder vào thùng rác cùng với các file bên trong (nếu chưa có)"""
    folder = db.folders.find_one({"_id": ObjectId(folder_id), "user_id": user_id})
    if not folder:
        raise HTTPException(status_code=404, detail="Folder không tồn tại")

    # Kiểm tra nếu folder đã có trong trash_bin
    existing = db.trash_bin.find_one({"user_id": user_id, "folder_id": folder_id})
    if existing:
        raise HTTPException(status_code=400, detail="Folder đã có sẵn trong thùng rác")

    # Chuyển folder và các file trong folder vào trash_bin
    files = list(db.items.find({"folder_id": folder_id}))
    for file in files:
        move_file_to_trash(user_id, str(file["_id"]))

    db.trash_bin.insert_one({
        "user_id": user_id,
        "folder_id": folder_id,
        "deleted_at": datetime.utcnow()
    })
    db.folders.update_one({"_id": ObjectId(folder_id)}, {"$set": {"is_deleted": True}})


def delete_folder_permanently(user_id: str, folder_id: str):
    """Xóa vĩnh viễn folder"""
    db.folders.delete_one({"_id": folder_id, "user_id": user_id})
    db.trash_bin.delete_one({"user_id": user_id, "folder_id": folder_id})

def clean_old_trash():
    """Xóa vĩnh viễn các file và folder trong thùng rác sau 30 ngày"""
    cutoff_date = datetime.utcnow() - timedelta(days=30)
    deleted_count = db.trash_bin.delete_many({"deleted_at": {"$lte": cutoff_date}}).deleted_count
    return deleted_count
