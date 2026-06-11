from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models.teacher import Teacher
from app.core.security import verify_password, create_access_token, get_password_hash
from app.dependencies import get_current_user
from app.schemas.common import APIResponse
from app.schemas.teacher import ChangePasswordRequest

router = APIRouter(prefix="/auth", tags=["认证"])


class LoginRequest(BaseModel):
    """登录请求体"""
    username: str
    password: str


@router.post("/login", summary="用户登录")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """
    教师/管理员登录接口，验证账号密码后返回 JWT access token。
    token 有效期由 ACCESS_TOKEN_EXPIRE_MINUTES 配置（默认 480 分钟）。
    """
    user = db.query(Teacher).filter(Teacher.username == req.username).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = create_access_token({"sub": str(user.id), "role": user.role})
    return APIResponse.success(
        data={
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "name": user.name,
                "role": user.role
            }
        },
        message="登录成功"
    )


@router.post("/logout", summary="用户登出")
def logout(current_user: Teacher = Depends(get_current_user)):
    """
    登出接口（JWT 为无状态，服务端无需操作，由客户端清除本地 token 即可）。
    """
    return APIResponse.success(message="已退出登录")


@router.post("/change-password", summary="修改密码")
def change_password(
    req: ChangePasswordRequest,
    current_user: Teacher = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改当前登录用户的密码，需先验证原密码"""
    if not verify_password(req.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="原密码错误")
    current_user.password_hash = get_password_hash(req.new_password)
    db.commit()
    return APIResponse.success(message="密码修改成功")
