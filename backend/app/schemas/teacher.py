from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class RoleEnum(str, Enum):
    """教师角色枚举"""
    teacher = "teacher"
    admin = "admin"


class TeacherBase(BaseModel):
    """教师基础字段"""
    username: str
    name: str
    phone: Optional[str] = None
    role: RoleEnum = RoleEnum.teacher


class TeacherCreate(TeacherBase):
    """创建教师时需要额外提供密码"""
    password: str


class TeacherUpdate(BaseModel):
    """更新教师信息（所有字段可选）"""
    name: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[RoleEnum] = None


class TeacherResponse(TeacherBase):
    """返回给前端的教师信息（不含密码）"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ChangePasswordRequest(BaseModel):
    """修改密码请求"""
    old_password: str
    new_password: str
