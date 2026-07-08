# 实训教学评价系统

基于 FastAPI + Vue 3 的实训教学评价平台，支持学生成果上传、AI 智能评价、教师主观评分、报表导出等功能。

## 技术栈

| 层 | 技术 |
|------|------|
| 后端 | Python FastAPI, SQLAlchemy (async), SQLite, JWT, bcrypt |
| 前端 | Vue 3, TypeScript, Pinia, Element Plus, ECharts, Axios |
| 部署 | Docker, Docker Compose, Nginx |

## 项目结构

```
software-bei/
├── backend/           # FastAPI 后端
│   ├── routers/       # API 路由
│   ├── models.py      # ORM 模型
│   ├── schemas.py     # 数据验证
│   ├── auth.py        # 认证 (JWT + bcrypt)
│   ├── config.py      # 环境配置
│   ├── database.py    # 数据库连接
│   ├── tests/         # pytest 单元测试
│   └── Dockerfile
├── frontend/          # Vue 3 前端
│   ├── src/
│   │   ├── api/       # API 请求层
│   │   ├── stores/    # Pinia 状态管理
│   │   ├── views/     # 页面组件
│   │   └── router/    # 路由配置
│   └── Dockerfile
└── docker-compose.yml # 一键部署
```

## 快速开始

### 方式一：Docker 部署（推荐）

```bash
docker compose up --build
```

访问 http://localhost

### 方式二：手动运行

**后端：**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**前端：**
```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

访问 http://localhost:5173

### 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |

其他账号需在登录页注册。

## API 接口

### 认证
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/register | 注册 |
| POST | /api/login | 登录 |
| GET | /api/users/me | 当前用户信息 |

### 用户管理（需 admin）
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/users | 用户列表 |
| POST | /api/users | 新增用户 |
| PUT | /api/users/{username} | 编辑用户 |
| DELETE | /api/users/{username} | 删除用户 |

### 提交与评价
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/upload | 上传文件 |
| GET | /api/submissions | 提交列表 |
| POST | /api/evaluate | AI 评价 |
| POST | /api/teacher-score | 教师主观评分 |

### 报表
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/report/excel/{project_id} | 导出 Excel |
| GET | /api/report/pdf/{project_id} | 导出 PDF |

## 运行测试

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest tests/ -v
```
