# 实验室信息管理服务平台 V1.0 项目开发文档

> **文档版本**：V1.1（已补充完善）  
> **最后更新**：2026-06-10

## 一、项目背景

目前学院实验室仪器借出采用纸质登记方式。

存在以下问题：

1. 查询历史记录困难
2. 容易出现漏登记
3. 仪器库存状态不清晰
4. 无法统计仪器使用情况
5. 归还情况难以追踪

因此设计一套实验室仪器借出登记系统，实现借出、归还、库存管理数字化。

---

## 二、项目目标

实现实验室仪器全生命周期管理，包括：

- 仪器入库
- 仪器查询
- 仪器借出
- 仪器归还
- 借用记录查询
- 库存统计

---

## 三、系统角色

### 管理员

实验室负责人

权限：

- 仪器入库
- 编辑仪器
- 删除仪器
- 查看所有记录
- 查看统计报表

### 教师

实验室值班老师

权限：

- 借出登记
- 归还登记
- 查询记录

---

## 四、核心业务流程

### 4.1 仪器入库流程

管理员新增仪器

填写：

- 仪器编号
- 仪器名称
- 仪器分类
- 存放位置
- 状态

系统生成库存记录

---

### 4.2 仪器借出流程

教师登录系统  
↓  
查询仪器  
↓  
确认可借  
↓  
填写借用信息  
↓  
确认借出  
↓  
系统自动修改状态：可借 → 已借出

---

### 4.3 仪器归还流程

教师查询借出记录  
↓  
确认仪器归还  
↓  
填写实际归还时间  
↓  
系统自动修改状态：已借出 → 可借

---

## 五、数据库设计

### 5.1 仪器表 `instrument`

| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | int | 主键，自增 |
| instrument_code | varchar | 仪器编号，唯一 |
| name | varchar | 仪器名称 |
| category | varchar | 仪器种类 |
| location | varchar | 存放位置 |
| status | enum | 可借 / 借出 / 维修 / 报废 |
| remark | text | 仪器描述 |
| created_at | datetime | 入库时间 |
| updated_at | datetime | 更新时间 |

### 5.2 教师表 `teacher`

| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | int | 主键 |
| username | varchar | 登录用户名 |
| password_hash | varchar | 哈希存储密码 |
| name | varchar | 教师姓名 |
| phone | varchar | 电话 |
| role | enum | teacher / admin |
| created_at | datetime | 注册时间 |

### 5.3 借出记录表 `borrow_record`

| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | int | 主键，自增 |
| instrument_id | varchar | 外键，关联 `instrument` |
| student_name | varchar | 学生姓名 |
| student_id | varchar | 学号 |
| student_class | varchar | 班级 |
| student_college | varchar | 学院 |
| student_phone | varchar | 电话 |
| teacher_id | int | 借出教师ID |
| borrow_time | datetime | 借出时间 |
| expected_return_time | datetime | 预期归还时间 |
| actual_return_time | datetime | 实际归还时间 |
| status | enum | 已借出 / 已归还 / 逾期 |
| remark | text | 备注 |
| created_at | datetime | 记录创建时间 |

---

## 六、前端页面

### 6.1 登录页

教师账号登录

---

### 6.2 首页

显示：

- 总仪器数量
- 可借数量
- 借出数量
- 维修数量

---

### 6.3 仪器管理页

列表显示：

- 编号
- 名称
- 分类
- 位置
- 状态
- 操作（编辑 / 删除）

---

### 6.4 借出登记页

填写：

- 学生姓名
- 学号
- 班级
- 学院
- 电话
- 仪器编号
- 预计归还时间
- 备注

---

### 6.5 归还登记页

显示借出记录，支持归还确认

---

### 6.6 借出记录页

支持查询：

- 按学号
- 按姓名
- 按仪器编号
- 按日期

---

## 七、后端接口

### 7.0 统一响应格式

所有接口返回统一结构：

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

列表接口 `data` 结构：

```json
{
  "items": [],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

### 7.1 认证模块

- POST `/auth/login` — 登录，返回JWT token
- POST `/auth/logout` — 登出
- POST `/auth/change-password` — 修改密码（需登录）

### 7.2 仪器模块

- GET `/instrument/list` — 分页列表，支持 keyword/status/category 过滤
- GET `/instrument/detail/{id}` — 仪器详情
- GET `/instrument/available` — 获取所有可借仪器（借出登记用）
- POST `/instrument/create` — 新增仪器（管理员）
- PUT `/instrument/update/{id}` — 编辑仪器（管理员）
- DELETE `/instrument/delete/{id}` — 删除仪器（管理员，仅可借状态可删）

### 7.3 借出模块

- POST `/borrow/create` — 借出登记（原子操作：创建记录+修改仪器状态）
- POST `/borrow/return/{id}` — 归还确认（记录实际归还时间+还原仪器状态）
- GET `/borrow/list` — 分页列表，支持多条件过滤
- GET `/borrow/detail/{id}` — 借出记录详情
- GET `/borrow/export` — 导出 CSV 文件

### 7.4 教师管理模块（管理员专属）

- GET `/teacher/list` — 教师列表
- POST `/teacher/create` — 新增教师账号
- PUT `/teacher/update/{id}` — 编辑教师信息
- DELETE `/teacher/delete/{id}` — 删除教师
- GET `/teacher/me` — 当前用户信息

### 7.5 统计模块

- GET `/dashboard/statistics` — 返回：总仪器数、可借数、借出数、维修数、报废数、今日借出、今日归还、逾期数

---

## 八、技术方案

| 层次 | 技术选型 | 说明 |
|------|---------|------|
| 前端框架 | Vue 3 + Vite | Composition API + 快速热重载 |
| 前端 UI | Element Plus | 企业级组件库 |
| 前端状态 | Pinia | 替代 Vuex，更简洁 |
| 前端请求 | Axios | 封装拦截器、Token注入 |
| 后端框架 | FastAPI | 高性能、自动生成API文档 |
| 数据库 ORM | SQLAlchemy 2.0 | 异步支持、类型安全 |
| 身份认证 | JWT（python-jose）| 无状态Token认证 |
| 密码安全 | bcrypt（passlib）| 哈希存储 |
| 数据库 | MySQL 8.0 | 主数据库 |
| 容器化 | Docker + Docker Compose | 一键启动所有服务 |
| 反向代理 | Nginx | 静态资源 + API 转发 |
| 运行环境 | Ubuntu 22.04 | 生产服务器 |

---

## 九、V1.0验收标准

### 功能验收
- ✅ 管理员能新增/编辑/删除仪器
- ✅ 教师能借出仪器（需填写学生信息）
- ✅ 教师能归还仪器
- ✅ 能查询全量借出记录（支持多条件筛选）
- ✅ 能统计库存状态
- ✅ 借出/归还操作自动变更仪器状态
- ✅ 支持导出 CSV 借出记录
- ✅ 角色权限区分正确（admin/teacher）
- ✅ 新增地点总览管理，支持地点创建及仪器批量转入
- ✅ 核心仪器数据与地点数据完全互通

### 非功能验收
- ✅ 所有表单有输入校验
- ✅ 接口有身份认证保护
- ✅ Docker 一键部署成功
- ✅ 系统连续运行稳定

---

## 十、开发顺序

1. 数据库设计 & ER图  
2. FastAPI项目初始化  
3. 用户认证（登录、JWT）  
4. 教师管理  
5. 仪器管理模块  
6. 借出登记模块  
7. 归还登记模块  
8. [x] 统计首页  
9. [x] 前端界面开发与美化  
10. [x] Docker部署 & 测试上线

---

## 十一、后续扩展（V2.0 / V3.0）

### V2.0
- 扫码借出与归还（二维码或条码）
- 二维码标签生成与打印
- 超期自动提醒（邮件 / 短信）
- 操作审计日志（记录所有关键操作）

### V3.0
- 手机端 / 微信小程序操作
- NFC 或单片机扫码终端对接
- 仪器损坏报修登记
- 仪器使用频率统计报表（图表可视化）
- 多实验室支持（多租户）

---

## 十二、项目目录结构

```
Laboratory instrument registration system/
├── backend/                  # FastAPI 后端
│   ├── app/
│   │   ├── main.py           # 应用入口
│   │   ├── database.py       # 数据库连接
│   │   ├── dependencies.py   # 依赖注入
│   │   ├── core/             # 核心配置、安全
│   │   ├── models/           # SQLAlchemy 模型
│   │   ├── schemas/          # Pydantic 模型
│   │   └── routers/          # API 路由
│   ├── requirements.txt
│   ├── .env
│   └── init_db.py            # 初始化数据库脚本
├── frontend/                 # Vue3 前端
│   ├── src/
│   │   ├── views/            # 页面组件
│   │   ├── components/       # 公共组件
│   │   ├── stores/           # Pinia 状态
│   │   ├── api/              # 接口封装
│   │   └── router/           # 路由配置
│   ├── package.json
│   └── vite.config.js
├── nginx/
│   └── nginx.conf            # Nginx 配置
├── docker-compose.yml        # 一键部署
└── project plan.md
```