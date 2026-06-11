# 仪器借出登记系统 V1.0

> 实验室仪器数字化管理平台

## 项目简介

基于 FastAPI + Vue3 的实验室仪器借出登记系统，实现仪器借出、归还、库存管理全流程数字化。

## 快速启动

### 方式一：Docker 一键部署（推荐）

```bash
# 启动所有服务（MySQL + 后端 + 前端）
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

访问：
- 前端：http://localhost
- 后端 API 文档：http://localhost/docs

### 方式二：本地开发模式

#### 后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（复制并修改）
copy .env.example .env

# 初始化数据库（需要先启动 MySQL）
python init_db.py

# 启动后端
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问：http://localhost:5173

## 默认账号

| 账号 | 密码 | 角色 |
|------|------|------|
| admin | admin123 | 管理员 |
| teacher1 | teacher123 | 教师 |

> ⚠️ 请在生产环境中及时修改默认密码！

## 系统功能

- 🔐 **用户认证**：JWT 身份验证，角色权限控制
- 📦 **仪器管理**：入库、编辑、删除、状态管理
- 📋 **借出登记**：填写学生信息、选择仪器、设定归还时间
- ↩️ **归还登记**：快速确认归还，自动更新仪器状态
- 📊 **借出记录**：多条件查询、CSV 导出
- 🏠 **数据看板**：实时统计库存和借出情况

## 技术栈

| 层次 | 技术 |
|------|------|
| 前端框架 | Vue 3 + Vite |
| 前端 UI | Element Plus |
| 前端状态 | Pinia |
| 后端框架 | FastAPI |
| 数据库 ORM | SQLAlchemy 2.0 |
| 数据库 | MySQL 8.0 |
| 认证 | JWT (python-jose) |
| 容器化 | Docker + Docker Compose |
| 反向代理 | Nginx |

## API 文档

启动后访问：http://localhost:8000/docs

## 目录结构

```
├── backend/          # FastAPI 后端
├── frontend/         # Vue3 前端
├── nginx/            # Nginx 配置
├── docker-compose.yml
└── project plan.md
```
