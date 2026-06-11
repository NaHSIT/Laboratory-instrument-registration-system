from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class BorrowRecord(Base):
    """仪器借出记录表"""
    __tablename__ = "borrow_record"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    instrument_id = Column(Integer, ForeignKey('instrument.id'), nullable=False, comment="仪器ID")
    student_name = Column(String(50), nullable=False, comment="学生姓名")
    student_id = Column(String(20), nullable=False, comment="学号")
    student_class = Column(String(50), nullable=True, comment="班级")
    student_college = Column(String(100), nullable=True, comment="学院")
    student_phone = Column(String(20), nullable=True, comment="学生电话")
    teacher_id = Column(Integer, ForeignKey('teacher.id'), nullable=False, comment="操作教师ID")
    borrow_time = Column(DateTime, default=datetime.now, comment="借出时间")
    expected_return_time = Column(DateTime, nullable=True, comment="预期归还时间")
    actual_return_time = Column(DateTime, nullable=True, comment="实际归还时间")
    status = Column(
        Enum('已借出', '已归还', '逾期'),
        default='已借出',
        nullable=False,
        comment="记录状态"
    )
    remark = Column(Text, nullable=True, comment="备注")
    created_at = Column(DateTime, default=datetime.now, comment="记录创建时间")

    # 关联仪器和教师
    instrument = relationship("Instrument", back_populates="borrow_records")
    teacher = relationship("Teacher", back_populates="borrow_records")
