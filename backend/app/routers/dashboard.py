from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, date
from app.database import get_db
from app.models.instrument import Instrument
from app.models.borrow_record import BorrowRecord
from app.models.teacher import Teacher
from app.schemas.common import APIResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["统计"])


@router.get("/statistics", summary="获取统计数据")
def get_statistics(
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """
    首页统计数据接口，返回：
    - 仪器总数及各状态数量
    - 借出记录总数、当前借出中数量、逾期数量
    - 今日新增借出和归还数量
    """
    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    # 仪器统计
    total_instruments = db.query(func.count(Instrument.id)).scalar()
    available_count = db.query(func.count(Instrument.id)).filter(
        Instrument.status == '在库',
        Instrument.location_type == '库房',
        Instrument.condition == '正常',
        Instrument.is_borrowable == True
    ).scalar()
    borrowed_count = db.query(func.count(Instrument.id)).filter(Instrument.status == '已借出').scalar()
    maintenance_count = db.query(func.count(Instrument.id)).filter(Instrument.condition == '维修').scalar()
    damaged_count = db.query(func.count(Instrument.id)).filter(Instrument.condition == '损坏').scalar()
    teaching_count = db.query(func.count(Instrument.id)).filter(Instrument.location_type == '实验室').scalar()

    # 借出记录统计
    total_borrows = db.query(func.count(BorrowRecord.id)).scalar()
    active_borrows = db.query(func.count(BorrowRecord.id)).filter(BorrowRecord.status == '已借出').scalar()
    overdue_count = db.query(func.count(BorrowRecord.id)).filter(BorrowRecord.status == '逾期').scalar()

    # 今日借出和归还数量
    borrowed_today = db.query(func.count(BorrowRecord.id)).filter(
        BorrowRecord.borrow_time >= today_start,
        BorrowRecord.borrow_time <= today_end
    ).scalar()

    returned_today = db.query(func.count(BorrowRecord.id)).filter(
        BorrowRecord.actual_return_time >= today_start,
        BorrowRecord.actual_return_time <= today_end
    ).scalar()

    return APIResponse.success(data={
        "total_instruments": total_instruments,
        "available_count": available_count,
        "borrowed_count": borrowed_count,
        "maintenance_count": maintenance_count,
        "damaged_count": damaged_count,
        "teaching_count": teaching_count,
        "total_borrows": total_borrows,
        "active_borrows": active_borrows,
        "overdue_count": overdue_count,
        "borrowed_today": borrowed_today,
        "returned_today": returned_today
    })
