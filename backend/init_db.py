"""
数据库初始化脚本
============================
运行方式（在 backend/ 目录下）:
    python init_db.py

功能：
- 自动创建所有数据库表（等效于 Base.metadata.create_all）
- 初始化管理员账号（admin / admin123）
- 初始化测试教师账号（teacher1 / teacher123）
- 插入 4 条示例仪器数据

注意：若管理员账号已存在则跳过初始化，不会重复插入数据。
"""
import sys
from app.database import engine, SessionLocal, Base
from app.models import Teacher, Instrument, BorrowRecord, Location  # noqa: F401（确保所有模型被加载）
from app.core.security import get_password_hash


def init_db():
    print("=" * 50)
    print("  实验室仪器登记系统 - 数据库初始化")
    print("=" * 50)

    print("\n[1/3] 正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("      ✓ 数据库表创建完成")

    db = SessionLocal()
    try:
        # ── 幂等检查：若管理员已存在则跳过 ─────────────────────────────────
        existing_admin = db.query(Teacher).filter(Teacher.username == "admin").first()
        if existing_admin:
            print("\n[跳过] 管理员账号已存在，无需重复初始化。")
            print("       若需重置数据，请先清空相关数据表后再运行本脚本。")
            return

        # ── 创建账号 ────────────────────────────────────────────────────────
        print("\n[2/3] 正在创建初始账号...")
        admin = Teacher(
            username="admin",
            password_hash=get_password_hash("admin123"),
            name="系统管理员",
            phone="13800000000",
            role="admin"
        )
        db.add(admin)

        teacher = Teacher(
            username="teacher1",
            password_hash=get_password_hash("teacher123"),
            name="测试教师",
            phone="13800000001",
            role="teacher"
        )
        db.add(teacher)
        print("      ✓ 管理员账号: admin / admin123")
        print("      ✓ 测试教师账号: teacher1 / teacher123")

        # ── 创建示例地点 ─────────────────────────────────────────────────────
        print("\n[3/4] 正在插入示例地点数据...")
        loc1 = Location(name="A区-01柜", location_type="库房", description="仪器存放大厅A区")
        loc2 = Location(name="电子实验室1", location_type="实验室", description="一楼电子实验专用")
        loc3 = Location(name="B区-01柜", location_type="库房", description="仪器存放大厅B区")
        loc4 = Location(name="B区-02柜", location_type="库房", description="仪器存放大厅B区")
        
        for loc in [loc1, loc2, loc3, loc4]:
            db.add(loc)
        db.commit() # commit to get IDs
        
        # ── 创建示例仪器 ─────────────────────────────────────────────────────
        print("\n[4/4] 正在插入示例仪器数据...")
        instruments = [
            Instrument(
                instrument_code="YQ-001",
                name="数字万用表",
                category="电测仪器",
                location_id=loc1.id,
                condition="正常",
                status="在库",
                remark="FLUKE 17B+ 数字万用表"
            ),
            Instrument(
                instrument_code="YQ-002",
                name="示波器",
                category="波形测量",
                location_id=loc2.id,
                condition="正常",
                status="在库",
                remark="RIGOL DS1054Z 4通道示波器"
            ),
            Instrument(
                instrument_code="YQ-003",
                name="信号发生器",
                category="信号源",
                location_id=loc3.id,
                condition="正常",
                status="在库",
                is_borrowable=False,
                remark="DDS函数信号发生器(不可借)"
            ),
            Instrument(
                instrument_code="YQ-004",
                name="直流稳压电源",
                category="电源设备",
                location_id=loc4.id,
                condition="维修",
                status="在库",
                remark="30V/5A 可调直流稳压电源，正在维修中"
            ),
        ]
        for inst in instruments:
            db.add(inst)

        db.commit()

        print(f"      ✓ 已插入 {len(instruments)} 条示例仪器数据")
        print("\n" + "=" * 50)
        print("  初始化完成！")
        print("  启动服务: uvicorn app.main:app --reload --port 8000")
        print("  接口文档: http://127.0.0.1:8000/docs")
        print("=" * 50)

    except Exception as e:
        db.rollback()
        print(f"\n[错误] 初始化失败: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
