from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.teacher import Teacher
from app.core.security import get_password_hash
from app.schemas.teacher import TeacherCreate, TeacherUpdate, TeacherResponse
from app.schemas.common import APIResponse
from app.dependencies import get_current_user, get_admin_user

router = APIRouter(prefix="/teacher", tags=["教师管理"])


@router.get("/me", summary="获取当前用户信息")
def get_me(current_user: Teacher = Depends(get_current_user)):
    """返回当前登录用户的个人信息"""
    return APIResponse.success(data=TeacherResponse.model_validate(current_user))


@router.get("/list", summary="教师列表（管理员）")
def list_teachers(
    db: Session = Depends(get_db),
    admin: Teacher = Depends(get_admin_user)
):
    """查询所有教师账号列表，仅管理员可访问"""
    teachers = db.query(Teacher).order_by(Teacher.id.asc()).all()
    return APIResponse.success(data=[TeacherResponse.model_validate(t) for t in teachers])


@router.post("/create", summary="新增教师（管理员）")
def create_teacher(
    data: TeacherCreate,
    db: Session = Depends(get_db),
    admin: Teacher = Depends(get_admin_user)
):
    """新建教师账号，用户名不可重复，密码自动哈希存储，仅管理员可操作"""
    existing = db.query(Teacher).filter(Teacher.username == data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    teacher = Teacher(
        username=data.username,
        password_hash=get_password_hash(data.password),
        name=data.name,
        phone=data.phone,
        role=data.role
    )
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return APIResponse.success(data=TeacherResponse.model_validate(teacher), message="教师账号创建成功")


@router.put("/update/{teacher_id}", summary="编辑教师（管理员）")
def update_teacher(
    teacher_id: int,
    data: TeacherUpdate,
    db: Session = Depends(get_db),
    admin: Teacher = Depends(get_admin_user)
):
    """更新教师信息（姓名、电话、角色），仅管理员可操作"""
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="教师不存在")
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(teacher, key, value)
    db.commit()
    db.refresh(teacher)
    return APIResponse.success(data=TeacherResponse.model_validate(teacher), message="更新成功")


@router.delete("/delete/{teacher_id}", summary="删除教师（管理员）")
def delete_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    admin: Teacher = Depends(get_admin_user)
):
    """
    删除教师账号，仅管理员可操作。
    业务规则：不允许管理员删除自己的账号。
    """
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="教师不存在")
    if teacher.id == admin.id:
        raise HTTPException(status_code=400, detail="不能删除自己的账号")
    db.delete(teacher)
    db.commit()
    return APIResponse.success(message="删除成功")
