from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
from app.database import get_db
from app.models.location import Location
from app.models.instrument import Instrument
from app.schemas.location import LocationCreate, LocationUpdate, LocationResponse
from app.schemas.instrument import InstrumentResponse
from app.routers.auth import get_current_user

router = APIRouter(
    prefix="/location",
    tags=["地点管理"]
)

@router.get("/list", response_model=Dict[str, Any])
def get_locations(
    keyword: str = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Location)
    if keyword:
        query = query.filter(Location.name.contains(keyword))
    
    total = query.count()
    locations = query.offset((page - 1) * page_size).limit(page_size).all()
    
    # We also want to return instrument count for each location
    results = []
    for loc in locations:
        inst_count = db.query(Instrument).filter(Instrument.location_id == loc.id).count()
        loc_dict = {
            "id": loc.id,
            "name": loc.name,
            "location_type": loc.location_type,
            "description": loc.description,
            "created_at": loc.created_at,
            "instrument_count": inst_count
        }
        results.append(loc_dict)

    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": results,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }

@router.get("/all")
def get_all_locations(db: Session = Depends(get_db)):
    """获取所有地点列表，不分页，用于下拉框"""
    locations = db.query(Location).all()
    return {
        "code": 200,
        "message": "success",
        "data": locations
    }

@router.post("/create")
def create_location(location: LocationCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_loc = db.query(Location).filter(Location.name == location.name).first()
    if db_loc:
        raise HTTPException(status_code=400, detail="地点名称已存在")
        
    new_loc = Location(**location.model_dump())
    db.add(new_loc)
    db.commit()
    db.refresh(new_loc)
    return {"code": 200, "message": "success", "data": new_loc}

@router.put("/update/{loc_id}")
def update_location(loc_id: int, location: LocationUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
        
    db_loc = db.query(Location).filter(Location.id == loc_id).first()
    if not db_loc:
        raise HTTPException(status_code=404, detail="地点不存在")
        
    if location.name and location.name != db_loc.name:
        exist = db.query(Location).filter(Location.name == location.name).first()
        if exist:
            raise HTTPException(status_code=400, detail="地点名称已存在")
            
    for key, value in location.model_dump(exclude_unset=True).items():
        setattr(db_loc, key, value)
        
    db.commit()
    db.refresh(db_loc)
    return {"code": 200, "message": "success", "data": db_loc}

@router.delete("/delete/{loc_id}")
def delete_location(loc_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
        
    db_loc = db.query(Location).filter(Location.id == loc_id).first()
    if not db_loc:
        raise HTTPException(status_code=404, detail="地点不存在")
        
    # Check if there are instruments
    inst_count = db.query(Instrument).filter(Instrument.location_id == loc_id).count()
    if inst_count > 0:
        raise HTTPException(status_code=400, detail=f"该地点下还有 {inst_count} 个仪器，无法删除")
        
    db.delete(db_loc)
    db.commit()
    return {"code": 200, "message": "success"}

@router.get("/detail/{loc_id}")
def get_location_detail(loc_id: int, db: Session = Depends(get_db)):
    db_loc = db.query(Location).filter(Location.id == loc_id).first()
    if not db_loc:
        raise HTTPException(status_code=404, detail="地点不存在")
        
    # Return location with all its instruments
    instruments = db.query(Instrument).filter(Instrument.location_id == loc_id).all()
    
    # Manually serialize instruments to include location_rel implicitly or explicitly as needed
    # We will use the response models in the data
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "location": {
                "id": db_loc.id,
                "name": db_loc.name,
                "location_type": db_loc.location_type,
                "description": db_loc.description,
            },
            "instruments": [InstrumentResponse.model_validate(inst).model_dump() for inst in instruments]
        }
    }

from pydantic import BaseModel
class BatchTransferRequest(BaseModel):
    instrument_ids: List[int]
    target_location_id: int

@router.post("/batch_transfer")
def batch_transfer(req: BatchTransferRequest, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
        
    target_loc = db.query(Location).filter(Location.id == req.target_location_id).first()
    if not target_loc:
        raise HTTPException(status_code=404, detail="目标地点不存在")
        
    instruments = db.query(Instrument).filter(Instrument.id.in_(req.instrument_ids)).all()
    for inst in instruments:
        inst.location_id = target_loc.id
        
    db.commit()
    return {"code": 200, "message": "批量转移成功", "data": {"transferred_count": len(instruments)}}
