from fastapi import APIRouter, HTTPException, Query, status, Depends
from models.user_model import User, LoginRequest
from services.auth_service import (
    get_hashed_password,
    create_access_token,
    verify_password,
    send_confirmation_email
)
from database.database import db
from utils.response import create_response
from utils.security import get_current_user
from bson import ObjectId

router = APIRouter()

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: User):
    """Đăng ký tài khoản mới và gửi email xác nhận"""
    if user.password != user.confirm_password:
        return create_response(
            status_code=400,
            status_text="error",
            message="Mật khẩu không khớp"
        )

    if db.users.find_one({"email": user.email}) or db.users.find_one({"username": user.username}):
        return create_response(
            status_code=400,
            status_text="error",
            message="Email hoặc username đã tồn tại"
        )

    user.password = get_hashed_password(user.password)
    user.confirm_password = get_hashed_password(user.confirm_password)
    user.confirmation = False  # Chưa xác nhận email

    new_user = db.users.insert_one(user.dict())
    send_confirmation_email(user.email)  # Gửi email xác nhận

    return create_response(
        status_code=201,
        status_text="success",
        message="Tạo tài khoản thành công. Vui lòng kiểm tra email để xác nhận.",
        data={"user_id": str(new_user.inserted_id)}
    )

@router.get("/confirm-email", status_code=status.HTTP_200_OK)
def confirm_email(email: str = Query(...)):
    """Xác nhận email khi người dùng bấm vào link"""
    db_user = db.users.find_one({"email": email})
    if not db_user:
        return create_response(
            status_code=404,
            status_text="error",
            message="Không tìm thấy tài khoản"
        )

    if db_user["confirmation"]:
        return create_response(
            status_code=200,
            status_text="info",
            message="Email đã được xác nhận trước đó"
        )

    db.users.update_one({"email": email}, {"$set": {"confirmation": True}})
    return create_response(
        status_code=200,
        status_text="success",
        message="Xác nhận email thành công. Bạn có thể đăng nhập ngay bây giờ"
    )

@router.post("/login", status_code=status.HTTP_200_OK)
def login(request: LoginRequest):
    """Đăng nhập tài khoản đã xác nhận email"""
    db_user = db.users.find_one({"$or": [{"email": request.identifier}, {"username": request.identifier}]})

    if not db_user or not verify_password(request.password, db_user["password"]):
        return create_response(
            status_code=400,
            status_text="error",
            message="Sai tài khoản hoặc mật khẩu"
        )

    if not db_user.get("confirmation", False):
        return create_response(
            status_code=403,
            status_text="error",
            message="Vui lòng xác nhận email trước khi đăng nhập"
        )
    try:
        access_token = create_access_token({"sub": db_user["email"]})
        return create_response(
            status_code=200,
            status_text="success",
            message="Đăng nhập thành công",
            data={"access_token": access_token, "token_type": "bearer", "is_admin": db_user.get("isAdmin", False)}
        )
    except HTTPException as e:
        return create_response(
            status_code=e.status_code,
            status_text="error",
            message=e.detail
        )
    
@router.get("/users", status_code=status.HTTP_200_OK)
def get_all_users(user=Depends(get_current_user)):
    """Lấy danh sách tất cả người dùng (chỉ admin mới được xem)"""
    if not user.get("isAdmin", False):
        return create_response(
            status_code=403,
            status_text="error",
            message="Bạn không có quyền truy cập"
        )

    users = list(db.users.find({}, {"password": 0}))  # Không trả password
    for user in users:
        for key in user:
            if isinstance(user[key], ObjectId):
                user[key] = str(user[key])
                
    return create_response(
        status_code=200,
        status_text="success",
        message="Lấy danh sách người dùng thành công",
        data=users
    )

@router.get("/users/{user_id}", status_code=status.HTTP_200_OK)
def get_user_by_id(user_id: str, user=Depends(get_current_user)):
    """Lấy thông tin 1 user theo ID (chỉ admin mới được xem)"""
    if not user.get("isAdmin", False):
        return create_response(
            status_code=403,
            status_text="error",
            message="Bạn không có quyền truy cập"
        )

    db_user = db.users.find_one({"_id": ObjectId(user_id)}, {"password": 0})
    if not db_user:
        return create_response(
            status_code=404,
            status_text="error",
            message="Không tìm thấy user"
        )
    
    for key in db_user:
        if isinstance(db_user[key], ObjectId):
            db_user[key] = str(db_user[key])

    return create_response(
        status_code=200,
        status_text="success",
        message="Lấy thông tin user thành công",
        data=db_user
    )
