# 萌界后端（Mengora API）

FastAPI + SQLAlchemy 2 + Alembic。当前实现框架阶段的最小链路：健康检查、游客创建、
退出登录、用户信息、宠物列表 / 创建 / 当前宠物 / 切换当前宠物。业务玩法尚未实现。

## 目录说明

| 目录 / 文件 | 职责 |
|---|---|
| `app/api/v1/` | 路由：参数解析与响应组装，不写业务规则 |
| `app/services/` | 业务规则与事务，一个请求一个事务，错误抛 `AppError` |
| `app/models/` | 17 张 SQLAlchemy 表模型，一个领域一个文件 |
| `app/schemas/` | Pydantic 请求 / 响应模型，字段与前端 `types/models.ts` 同名 |
| `app/core/` | 配置、日志与请求 ID、错误码、统一响应、令牌与时间工具 |
| `app/db/` | ORM 基类、跨库兼容类型、引擎与会话 |
| `app/content/` | 服务端下发的全部用户可见文案（JSON），受合规脚本扫描 |
| `alembic/versions/` | 数据库迁移；`0001_initial_schema.py` 建全部表，无业务数据 |
| `tests/` | pytest：迁移、健康检查、鉴权、宠物链路、合规脚本自测 |

## 配置

复制 `.env.example` 为 `.env` 后修改（`.env` 不入库）：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ENV` | `development` | `production` 时禁止 SQLite 与通配 CORS |
| `DATABASE_URL` | `sqlite:///./dev.db` | 生产填 `postgresql+psycopg://...` |
| `CORS_ORIGINS` | 本地 5173 两个地址 | 逗号分隔 |
| `TOKEN_TTL_DAYS` | `30` | 不透明令牌有效期 |
| `HOST` / `PORT` | `127.0.0.1` / `8000` | uvicorn 监听 |

不透明令牌只把 SHA-256 哈希存入 `auth_tokens`，退出时写 `revoked_at` 立即失效。
所有时间以 UTC 存库；北京自然日只在 `app/core/time_utils.py` 计算。

## 启动与迁移

在 `backend/` 目录执行（Windows 用虚拟环境内的解释器）：

```bash
.venv/Scripts/python.exe -m alembic upgrade head
.venv/Scripts/python.exe -m uvicorn app.main:app --reload --port 8000
```

接口文档：`http://127.0.0.1:8000/docs`（`ENV=production` 时关闭）。
回滚：`alembic downgrade base`。

## 测试与规范

```bash
.venv/Scripts/python.exe -m pytest
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe -m ruff format --check .
```

测试用 `tests/conftest.py` 为每个测试函数创建临时 SQLite 文件、执行真实 Alembic
迁移并覆盖 `get_db` 依赖，不污染 `dev.db`。

## 如何新增功能

1. 新表：先写 `app/models/` 模型，再 `alembic revision --autogenerate -m "..."`，
   人工检查迁移，最后在 SQLite 上跑 pytest；PG 特有类型写两种方言变体。
2. 新接口：在 `app/api/v1/` 增加路由，调用 `app/services/` 服务层；统一用 `ok()`
   返回成功响应，业务错误抛 `AppError`，不要手写错误响应。
3. 用户可见文案：后端下发的文案只能放 `app/content/`，并运行合规检查。

## 双库兼容注意点

- 主键用 `pk_id()`：SQLite 为 INTEGER 自增，PostgreSQL 为 BIGINT；
- JSON 用 `CompatJSON`：PostgreSQL 为 JSONB，SQLite 为 TEXT；
- 金额用整数「分」，不用 Decimal；
- SQLite 仅在本地单进程开发使用（uvicorn 不加 `--workers`）；
- `users.current_pet_id` 不建数据库外键，由服务层保证归属。
