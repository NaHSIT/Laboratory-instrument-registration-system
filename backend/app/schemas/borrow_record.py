from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum
from app.schemas.instrument import InstrumentResponse
from app.schemas.teacher import TeacherResponse


class BorrowStatusEnum(str, Enum):
    """借出记录状态枚举"""
    borrowed = "已借出"
    returned = "已归还"
    overdue = "逾期"


class BorrowRecordCreate(BaseModel):
    """创建借出记录所需字段"""
    instrument_id: int
    student_name: str
    student_id: str
    student_class: Optional[str] = None
    student_college: Optional[str] = None
    student_phone: Optional[str] = None
    expected_return_time: Optional[datetime] = None
    remark: Optional[str] = None


class BorrowRecordResponse(BaseModel):
    """借出记录完整响应，包含关联的仪器和教师信息"""
    id: int
    instrument_id: int
    student_name: str
    student_id: str
    student_class: Optional[str] = None
    student_college: Optional[str] = None
    student_phone: Optional[str] = None
    teacher_id: int
    borrow_time: datetime
    expected_return_time: Optional[datetime] = None
    actual_return_time: Optional[datetime] = None
    status: BorrowStatusEnum
    remark: Optional[str] = None
    created_at: datetime
    instrument: Optional[InstrumentResponse] = None
    teacher: Optional[TeacherResponse] = None

    class Config:
        from_attributes = True
