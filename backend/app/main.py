from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.models import Teacher, Instrument, BorrowRecord  # 确保所有模型被加载
from app.routers import auth, instrument, borrow, teacher, dashboard, location

# 启动时自动创建所有数据库表（如果不存在）
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="实验室信息管理服务平台",
    description="高校实验室资产、借出、归还综合管理系统 API",
    version="1.0.0",
    docs_url="/docs",    # Swagger UI 地址
    redoc_url="/redoc"   # ReDoc 地址
)

# ── CORS 跨域配置 ──────────────────────────────────────────────────────────────
# 开发环境允许所有来源；生产环境请修改 allow_origins 为具体前端域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 路由注册 ───────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(instrument.router)
app.include_router(borrow.router)
app.include_router(teacher.router)
app.include_router(dashboard.router)
app.include_router(location.router)


@app.get("/", tags=["根路由"])
def root():
    """根路由：系统存活检测"""
    return {"message": "实验室信息管理服务平台 API 正常运行", "version": "1.0.0", "docs": "/docs"}


@app.get("/health", tags=["健康检查"])
def health_check():
    """健康检查接口（供反向代理/容器探针使用）"""
    return {"status": "ok"}
