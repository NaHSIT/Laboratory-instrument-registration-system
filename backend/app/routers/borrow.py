from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import Optional
from datetime import datetime, date
import csv
import io
from app.database import get_db
from app.models.borrow_record import BorrowRecord
from app.models.instrument import Instrument
from app.models.teacher import Teacher
from app.schemas.borrow_record import BorrowRecordCreate, BorrowRecordResponse
from app.schemas.common import APIResponse, PaginatedData
from app.dependencies import get_current_user

router = APIRouter(prefix="/borrow", tags=["借出管理"])


def _update_overdue_records(db: Session):
    """
    批量检查并更新逾期状态：
    将所有'已借出'且超过预期归还时间的记录标记为'逾期'。
    """
    overdue_records = db.query(BorrowRecord).filter(
        BorrowRecord.status == '已借出',
        BorrowRecord.expected_return_time.isnot(None),
        BorrowRecord.expected_return_time < datetime.now()
    ).all()
    for r in overdue_records:
        r.status = '逾期'
    if overdue_records:
        db.commit()


@router.post("/create", summary="借出登记")
def create_borrow(
    data: BorrowRecordCreate,
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """
    借出登记接口（原子操作）：
    1. 验证仪器存在且状态为'可借'
    2. 创建借出记录
    3. 将仪器状态更新为'借出'
    """
    instrument = db.query(Instrument).filter(Instrument.id == data.instrument_id).first()
    if not instrument:
        raise HTTPException(status_code=404, detail="仪器不存在")
    if instrument.status != '在库':
        raise HTTPException(status_code=400, detail=f"仪器当前处于'{instrument.status}'状态，无法借出")
    if instrument.location_type != '库房':
        raise HTTPException(status_code=400, detail="只有存放在库房的仪器才能借出")
    if not instrument.is_borrowable:
        raise HTTPException(status_code=400, detail="该仪器被标记为不可借出")
    if instrument.condition != '正常':
        raise HTTPException(status_code=400, detail=f"该仪器状况为'{instrument.condition}'，不可借出")

    record = BorrowRecord(
        **data.model_dump(),
        teacher_id=current_user.id,
        borrow_time=datetime.now(),
        status='已借出'
    )
    instrument.status = '已借出'
    db.add(record)
    db.commit()
    db.refresh(record)
    return APIResponse.success(data={"id": record.id}, message="借出登记成功")


@router.post("/return/{record_id}", summary="归还登记")
def return_instrument(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """
    归还登记接口（原子操作）：
    1. 验证借出记录存在且未归还
    2. 记录实际归还时间，状态改为'已归还'
    3. 将仪器状态恢复为'可借'
    """
    record = db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="借出记录不存在")
    if record.status == '已归还':
        raise HTTPException(status_code=400, detail="该仪器已归还")

    record.actual_return_time = datetime.now()
    record.status = '已归还'

    instrument = db.query(Instrument).filter(Instrument.id == record.instrument_id).first()
    if instrument:
        instrument.status = '在库'

    db.commit()
    return APIResponse.success(message="归还成功")


@router.get("/list", summary="借出记录列表（分页）")
def list_borrows(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    keyword: Optional[str] = Query(None, description="关键词（学生姓名或学号）"),
    status: Optional[str] = Query(None, description="状态筛选"),
    instrument_code: Optional[str] = Query(None, description="仪器编号模糊匹配"),
    start_date: Optional[date] = Query(None, description="借出日期起始（YYYY-MM-DD）"),
    end_date: Optional[date] = Query(None, description="借出日期结束（YYYY-MM-DD）"),
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """
    分页查询借出记录，查询前先批量更新逾期状态。
    支持学生姓名/学号关键词、状态、仪器编号、日期范围筛选。
    """
    # 先更新逾期状态
    _update_overdue_records(db)

    query = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.instrument),
        joinedload(BorrowRecord.teacher)
    )

    if keyword:
        query = query.filter(
            or_(
                BorrowRecord.student_name.contains(keyword),
                BorrowRecord.student_id.contains(keyword)
            )
        )
    if status:
        query = query.filter(BorrowRecord.status == status)
    if instrument_code:
        query = query.join(Instrument).filter(Instrument.instrument_code.contains(instrument_code))
    if start_date:
        query = query.filter(BorrowRecord.borrow_time >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        query = query.filter(BorrowRecord.borrow_time <= datetime.combine(end_date, datetime.max.time()))

    total = query.count()
    items = query.order_by(BorrowRecord.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return APIResponse.success(
        data=PaginatedData(
            items=[BorrowRecordResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            page_size=page_size
        )
    )


@router.get("/detail/{record_id}", summary="借出记录详情")
def get_borrow_detail(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """根据记录 ID 查询单条借出记录详情（含关联仪器和教师信息）"""
    record = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.instrument),
        joinedload(BorrowRecord.teacher)
    ).filter(BorrowRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    return APIResponse.success(data=BorrowRecordResponse.model_validate(record))


@router.get("/export", summary="导出借出记录CSV")
def export_borrows(
    db: Session = Depends(get_db),
    current_user: Teacher = Depends(get_current_user)
):
    """
    导出全量借出记录为 CSV 文件。
    响应头包含 BOM（\\ufeff）以确保 Excel 正确识别 UTF-8 中文。
    """
    records = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.instrument),
        joinedload(BorrowRecord.teacher)
    ).order_by(BorrowRecord.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    # 写入表头
    writer.writerow([
        "记录ID", "仪器编号", "仪器名称",
        "学生姓名", "学号", "班级", "学院", "学生电话",
        "操作教师", "借出时间", "预期归还时间", "实际归还时间",
        "状态", "备注"
    ])
    # 写入数据行
    for r in records:
        writer.writerow([
            r.id,
            r.instrument.instrument_code if r.instrument else "",
            r.instrument.name if r.instrument else "",
            r.student_name,
            r.student_id,
            r.student_class or "",
            r.student_college or "",
            r.student_phone or "",
            r.teacher.name if r.teacher else "",
            r.borrow_time.strftime("%Y-%m-%d %H:%M:%S") if r.borrow_time else "",
            r.expected_return_time.strftime("%Y-%m-%d %H:%M:%S") if r.expected_return_time else "",
            r.actual_return_time.strftime("%Y-%m-%d %H:%M:%S") if r.actual_return_time else "",
            r.status,
            r.remark or ""
        ])

    output.seek(0)
    # 添加 UTF-8 BOM，确保 Excel 正确显示中文
    bom = '\ufeff'
    content = bom + output.getvalue()

    return StreamingResponse(
        iter([content.encode('utf-8')]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=borrow_records.csv"}
    )
