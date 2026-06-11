from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


from .location import LocationResponse


class ConditionEnum(str, Enum):
    normal = "正常"
    maintenance = "维修"
    damaged = "损坏"


class StatusEnum(str, Enum):
    in_stock = "在库"
    borrowed = "已借出"


class InstrumentBase(BaseModel):
    """仪器基础字段"""
    instrument_code: str
    name: str
    category: Optional[str] = None
    location_id: Optional[int] = None
    condition: ConditionEnum = ConditionEnum.normal
    status: StatusEnum = StatusEnum.in_stock
    is_borrowable: bool = True
    remark: Optional[str] = None


class InstrumentCreate(InstrumentBase):
    """新增仪器（复用基础字段）"""
    pass


class InstrumentUpdate(BaseModel):
    """编辑仪器信息（所有字段可选）"""
    name: Optional[str] = None
    category: Optional[str] = None
    location_id: Optional[int] = None
    condition: Optional[ConditionEnum] = None
    status: Optional[StatusEnum] = None
    is_borrowable: Optional[bool] = None
    remark: Optional[str] = None

class InstrumentLocationUpdate(BaseModel):
    """变更仪器地点及状态"""
    location_id: Optional[int] = None
    condition: Optional[ConditionEnum] = None


class InstrumentResponse(InstrumentBase):
    """返回给前端的仪器信息"""
    id: int
    created_at: datetime
    updated_at: datetime
    location_rel: Optional[LocationResponse] = None

    class Config:
        from_attributes = True
