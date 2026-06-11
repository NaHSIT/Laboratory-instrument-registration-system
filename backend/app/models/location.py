from sqlalchemy import Column, Integer, String, Enum, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Location(Base):
    """地点表"""
    __tablename__ = "location"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, comment="地点名称 (e.g., A栋301)")
    location_type = Column(Enum('实验室', '库房'), default='库房', nullable=False, comment="地点类型")
    description = Column(String(200), nullable=True, comment="地点描述")
    created_at = Column(DateTime, default=datetime.now)

    instruments = relationship("Instrument", back_populates="location_rel")
