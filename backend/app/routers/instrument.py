from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from app.database import get_db
from app.models.instrument import Instrument
from app.models.teacher import Teacher
import csv
import io
from app.schemas.instrument import InstrumentCreate, InstrumentUpdate, InstrumentResponse, InstrumentLocationUpdate
from app.schemas.common import APIResponse, PaginatedData
from app.dependencies import get_current_user, get_admin_user

router = APIRouter(prefix="/instrument", tags=["仪器管理"])


@router.get("/list", summary="仪器列表（分页）")
def list_instruments(
    page: int = Query(1, ge=1, description="页码，从1开始"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    keyword: Optional[str] = Query(None, description="关键词（匹配仪器名称或编号）"),
    status: Optional[str] = Query(None, description="借出状态筛选"),
    condition: Optional[str] = Query(None, description="状况筛选"),
    location_id: Optional[int] = Query(None, description="地点ID筛选"),
    category: Optional[str] = Query(None, description="分类筛选"),
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """分页查询仪器列表，支持关键词、状态、分类、位置筛选"""
    query = db.query(Instrument)
    if keyword:
        query = query.filter(
            or_(
                Instrument.name.contains(keyword),
                Instrument.instrument_code.contains(keyword)
            )
        )
    if status:
        query = query.filter(Instrument.status == status)
    if condition:
        query = query.filter(Instrument.condition == condition)
    if category:
        query = query.filter(Instrument.category == category)
    if location_id:
        query = query.filter(Instrument.location_id == location_id)

    total = query.count()
    items = query.order_by(Instrument.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
    return APIResponse.success(
        data=PaginatedData(
            items=[InstrumentResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            page_size=page_size
        )
    )


@router.get("/available", summary="获取可借仪器列表")
def list_available_instruments(
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """返回所有可借的仪器（库房、未借出、状态正常且标记为可借）"""
    items = db.query(Instrument).filter(
        Instrument.status == '在库',
        Instrument.condition == '正常',
        Instrument.is_borrowable == True
    ).all()
    return APIResponse.success(data=[InstrumentResponse.model_validate(i) for i in items])


@router.get("/detail/{instrument_id}", summary="仪器详情")
def get_instrument(
    instrument_id: int,
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """根据 ID 查询单个仪器详情"""
    instrument = db.query(Instrument).filter(Instrument.id == instrument_id).first()
    if not instrument:
        raise HTTPException(status_code=404, detail="仪器不存在")
    return APIResponse.success(data=InstrumentResponse.model_validate(instrument))


@router.post("/create", summary="新增仪器（管理员）")
def create_instrument(
    data: InstrumentCreate,
    db: Session = Depends(get_db),
    admin: Teacher = Depends(get_admin_user)
):
    """新增仪器入库，仪器编号不可重复，仅管理员可操作"""
    existing = db.query(Instrument).filter(Instrument.instrument_code == data.instrument_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="仪器编号已存在")
    instrument = Instrument(**data.model_dump())
    db.add(instrument)
    db.commit()
    db.refresh(instrument)
    return APIResponse.success(data=InstrumentResponse.model_validate(instrument), message="仪器入库成功")


@router.put("/update/{instrument_id}", summary="编辑仪器（管理员）")
def update_instrument(
    instrument_id: int,
    data: InstrumentUpdate,
    db: Session = Depends(get_db),
    admin: Teacher = Depends(get_admin_user)
):
    """更新仪器信息，仅传入需要修改的字段，仅管理员可操作"""
    instrument = db.query(Instrument).filter(Instrument.id == instrument_id).first()
    if not instrument:
        raise HTTPException(status_code=404, detail="仪器不存在")
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(instrument, key, value)
    db.commit()
    db.refresh(instrument)
    return APIResponse.success(data=InstrumentResponse.model_validate(instrument), message="更新成功")


@router.put("/location/{instrument_id}", summary="变更仪器地点及状态（教师）")
def update_instrument_location(
    instrument_id: int,
    data: InstrumentLocationUpdate,
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """教师变更仪器地点、状况（不包括修改名称等基本信息）"""
    instrument = db.query(Instrument).filter(Instrument.id == instrument_id).first()
    if not instrument:
        raise HTTPException(status_code=404, detail="仪器不存在")
    if instrument.status == '已借出' and data.location_id is not None:
        raise HTTPException(status_code=400, detail="已借出的仪器无法变更地点")
        
    if data.location_id is not None:
        instrument.location_id = data.location_id
    if data.condition is not None:
        instrument.condition = data.condition.value
        
    db.commit()
    db.refresh(instrument)
    return APIResponse.success(data=InstrumentResponse.model_validate(instrument), message="地点/状况变更成功")


@router.delete("/delete/{instrument_id}", summary="删除仪器（管理员）")
def delete_instrument(
    instrument_id: int,
    db: Session = Depends(get_db),
    admin: Teacher = Depends(get_admin_user)
):
    """
    删除仪器，仅管理员可操作。
    业务规则：仅允许删除在库状态的仪器。
    """
    instrument = db.query(Instrument).filter(Instrument.id == instrument_id).first()
    if not instrument:
        raise HTTPException(status_code=404, detail="仪器不存在")
    if instrument.status != '在库':
        raise HTTPException(status_code=400, detail="仅可删除在库状态的仪器")
    db.delete(instrument)
    db.commit()
    return APIResponse.success(message="删除成功")
