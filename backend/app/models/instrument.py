from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Instrument(Base):
    """实验室仪器信息表"""
    __tablename__ = "instrument"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    instrument_code = Column(String(50), unique=True, nullable=False, index=True, comment="仪器编号")
    name = Column(String(100), nullable=False, comment="仪器名称")
    category = Column(String(50), nullable=True, comment="仪器分类")
    location_id = Column(Integer, ForeignKey("location.id"), nullable=True, comment="关联地点ID")
    condition = Column(Enum('正常', '维修', '损坏'), default='正常', nullable=False, comment="状况标志")
    status = Column(
        Enum('在库', '已借出'),
        default='在库',
        nullable=False,
        comment="借出状态"
    )
    is_borrowable = Column(Boolean, default=True, nullable=False, comment="是否可借(库房仪器)")
    remark = Column(Text, nullable=True, comment="备注描述")
    created_at = Column(DateTime, default=datetime.now, comment="入库时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # 关联借出记录
    borrow_records = relationship("BorrowRecord", back_populates="instrument")
    # 关联地点
    location_rel = relationship("Location", back_populates="instruments")
