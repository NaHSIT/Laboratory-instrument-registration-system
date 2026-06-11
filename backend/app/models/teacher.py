from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Teacher(Base):
    """教师/管理员账号表"""
    __tablename__ = "teacher"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True, comment="登录用户名")
    password_hash = Column(String(255), nullable=False, comment="哈希密码")
    name = Column(String(50), nullable=False, comment="真实姓名")
    phone = Column(String(20), nullable=True, comment="联系电话")
    role = Column(Enum('teacher', 'admin'), default='teacher', nullable=False, comment="角色")
    created_at = Column(DateTime, default=datetime.now, comment="注册时间")

    # 关联借出记录
    borrow_records = relationship("BorrowRecord", back_populates="teacher")
