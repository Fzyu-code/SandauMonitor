# 智能网络监控平台

基于 Zabbix-Grafana 的智能网络监控平台 - 从 0 到 1 的完整开发实现。

## 项目概述

本项目是一个企业级网络监控管理平台，集成了 Zabbix 监控系统和 Grafana 可视化面板，并在此基础上增加了：

- 多用户认证与权限管理
- 智能告警知识库推荐
- 设备自动纳管功能

## 技术栈

### 后端
- Python 3.9+ / FastAPI
- SQLAlchemy + PyMySQL
- JWT 认证
- Zabbix API 集成
- APScheduler 定时任务

### 前端
- Vue 3 + Vite
- Element Plus
- Pinia 状态管理
- vue-router + axios

## 项目结构

```
workspace/
├── backend/                 # 后端项目
│   ├── app/
│   │   ├── api/v1/        # API 路由
│   │   ├── core/          # 核心配置
│   │   ├── models/       # 数据库模型
│   │   ├── schemas/      # Pydantic 模型
│   │   ├── services/      # 业务逻辑
│   │   └── tasks/        # 定时任务
│   ├── requirements.txt
│   └── init_db.py         # 数据库初始化
│
├── frontend/              # 前端项目
│   ├── src/
│   │   ├── api/          # API 调用
│   │   ├── layouts/      # 布局组件
│   │   ├── router/       # 路由配置
│   │   ├── stores/       # Pinia 状态
│   │   ├── utils/        # 工具函数
│   │   └── views/       # 页面组件
│   └── package.json
│
└── PRDs/                 # 需求文档
    ├── PRD.md            # 产品需求文档
    ├── UI.md             # UI 设计文档
    └── development.md    # 技术开发文档
```

## 快速开始

### 1. 环境要求

- Python 3.9+
- Node.js 18+
- MySQL 8.0+

### 2. 后端配置

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（在 app/core/config.py 中或创建 .env）
# 数据库连接信息请参考 app/core/config.py 中的默认值

# 初始化数据库（创建表和默认管理员账户）
python init_db.py

# 启动后端服务
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 3. 前端配置

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 4. 访问系统

- 前端：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

### 5. 登录信息

- 默认管理员账户：admin
- 默认密码：admin123

## 功能模块

| 模块 | 功能描述 |
|------|----------|
| 登录认证 | JWT 多用户登录 |
| 首页仪表盘 | 嵌入 Grafana 面板 |
| 告警中心 | 告警列表 + 知识库推荐解决方案 |
| 知识库管理 | 故障解决方案 CRUD |
| 设备纳管 | 自动添加到 Zabbix 监控 |
| 用户管理 | 用户增删改查（仅管理员） |

## API 接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/v1/auth/login | 用户登录 |
| GET | /api/v1/users | 获取用户列表 |
| POST | /api/v1/users | 创建用户 |
| GET | /api/v1/kb | 获取知识库列表 |
| POST | /api/v1/kb | 创建知识库条目 |
| GET | /api/v1/alerts | 获取告警列表 |
| GET | /api/v1/alerts/{id}/solutions | 获取推荐解决方案 |
| POST | /api/v1/devices/nanoguan | 设备纳管 |

## 配置说明

### Zabbix 配置

在 `app/core/config.py` 中配置：

```python
ZABBIX_URL = "http://192.168.134.24:18080/api_jsonrpc.php"
ZABBIX_USER = "Admin"
ZABBIX_PASSWORD = "zabbix"
```

### Grafana 配置

确保 Grafana 已启用匿名访问和嵌入支持：

```ini
[auth.anonymous]
enabled = true

[security]
allow_embedding = true
```

### 数据库配置

在 `app/core/config.py` 中配置数据库连接：

```python
DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = "123456"
DB_NAME = "smart_nms"
```

## 开发说明

### 后端开发

- API 路由：`app/api/v1/`
- 数据模型：`app/models/`
- 业务逻辑：`app/services/`
- 定时任务：`app/tasks/`

### 前端开发

- 页面组件：`src/views/`
- 路由配置：`src/router/index.js`
- 状态管理：`src/stores/`
- API 调用：`src/api/`

## 部署建议

1. **开发环境**：使用 `npm run dev` 和 `uvicorn` 分别运行前后端
2. **生产环境**：
   - 前端：`npm run build` 构建静态文件，由 Nginx 提供服务
   - 后端：使用 Gunicorn 或 uvicorn 部署

## 注意事项

1. 首次使用请运行 `python init_db.py` 初始化数据库
2. 默认管理员账户 admin/admin123，请及时修改密码
3. 确保 Zabbix 和 Grafana 服务正常运行
4. 设备纳管功能需要在 Zabbix 中存在对应模板和主机组

## 文档参考

- 产品需求文档：[PRDs/PRD.md](PRDs/PRD.md)
- UI 设计文档：[PRDs/UI.md](PRDs/UI.md)
- 技术开发文档：[PRDs/development.md](PRDs/development.md)
