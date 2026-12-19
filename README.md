![萌界 Mengora Banner](assets/banner.svg)

# 萌界 Mengora

**一个让人人都能「云养」一只宠物的宠物世界。** 这是一个认真做产品设计的开源起点：
PRD、架构评审、17 张数据表的迁移和可直接运行的前后端骨架，都已放在仓库里。

![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)
![Vue 3](https://img.shields.io/badge/Vue%203-3.4%2B-4FC08D?logo=vuedotjs&logoColor=white)
![uni-app](https://img.shields.io/badge/uni--app-H5-3E7BFA)
![PRD](https://img.shields.io/badge/PRD-v1.1-7C4DFF)
![License](https://img.shields.io/badge/License-Apache--2.0-1E88E5)

## 为什么值得看

- **最小可运行闭环**：创建游客 → 领养宠物 → 查看五项状态 → 切换当前宠物；后端 24 个、前端 17 个测试全部通过。
- **真宠数字分身路线图**：从 V1 的云养宠物，到 V2 的互动增强、V3 的 AI 捏宠与开放合作，演进路径写在 PRD 里，不是一句口号。
- **合规优先的玩法设计**：V1 明确不碰真钱；仓库自带合规脚本，自动扫描依赖清单与用户可见文案，误报走 allowlist。
- **工程骨架可以直接跑**：FastAPI + SQLAlchemy 2 + Alembic（17 张表）+ uni-app H5，一条 `bash scripts/check.sh` 跑完全部检查。
- **文档齐全**：产品需求、架构评审、框架实现设计、验收报告都在 `docs/`，适合拿来做二次开发或学习参考。

## 当前状态

> 本仓库处于**框架阶段**：只有可运行的技术骨架和上面那条最小链路。
> 捏宠界面、照顾玩法、商店、医院、任务、储蓄罐、徽章、日记、海报、埋点报表等功能
> **尚未实现**，仅在模型、目录和接口约定上预留了位置。
>
> 我们把未完成的部分明说，因为诚实比演示截图更有用。想一起把它做出来？见 [如何贡献](#如何贡献)。

## 路线图

| 版本 | 方向 | 状态 |
|---|---|---|
| V1 | 云养宠物闭环：捏宠、照顾、每日任务、萌币、云超市、云医院、储蓄罐、海报 | 规划中（本仓库仅框架 + 数据模型） |
| V1.1 | 成长阶段、训练小游戏、房间装饰、邀请奖励、心愿任务、未成年人模式 | 规划中 |
| V2 | 真宠档案与疫苗提醒、商家入驻与审核、店铺展示与在线交易、到店预约、好友互访 | 设想 |
| V3 | AI 照片生成形象、云寄养、就诊记录回写、与持牌机构合作的真实目标储蓄 | 设想 |

详细规则与范围见 [PRD v1.1](docs/01-PRD-萌界-产品需求文档.md)。

## 文档导航

| 文档 | 说明 |
|---|---|
| [产品需求文档 v1.1](docs/01-PRD-萌界-产品需求文档.md) | 用户故事、V1 规则、版本范围与待确认问题 |
| [架构评审与技术方案](docs/02-架构评审与技术方案-萌界.md) | 技术选型、数据模型、合规与风险评审 |
| [框架阶段实现设计与任务列表](docs/03-框架阶段实现设计与任务列表.md) | 目录结构、接口约定、T01–T05 与验收条目 |
| [框架阶段验收报告](docs/04-框架阶段验收报告.md) | QA 编写中，完成后补充 |

## 快速开始

三步跑起来（Windows 请用 Git Bash）：

```bash
# 1. 安装依赖 + 生成 .env + 执行数据库迁移
bash scripts/setup.sh

# 2. 启动后端（接口文档 http://127.0.0.1:8000/docs）
cd backend && .venv/Scripts/python.exe -m uvicorn app.main:app --reload --port 8000

# 3. 另开终端启动前端 H5（默认 http://127.0.0.1:5173）
cd frontend && npm run dev:h5
```

macOS / Linux 把 `.venv/Scripts/python.exe` 换成 `.venv/bin/python`。
启动后可走通：自动创建游客 → 首页创建宠物 → 显示五项状态 → 「我的」页切换当前宠物。

## 如何贡献

欢迎从这些地方下手，门槛从低到高：

- **写前端页面**：把 `src/pages/` 的占位页做成真正的宠物房间；先看 `frontend/README.md`。
- **补接口测试**：为 `backend/app/api/v1/` 的新接口补 pytest，沿用 `tests/conftest.py` 的临时库模式。
- **补文案库**：在 `backend/app/content/` 增加服务端下发文案，并通过合规检查。
- **完善文档**：修正 README、补充 API 示例、把 PRD 的待确认问题整理成 issue。

提交前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 并运行 `bash scripts/check.sh`；
参与讨论即表示同意 [行为准则](CODE_OF_CONDUCT.md)。

## 许可证

本项目使用 [Apache License 2.0](LICENSE)，详见仓库根目录 `LICENSE` 文件。

---

## 工程说明

以下内容是面向日常开发的细节说明；想快速上手请看上面的「快速开始」。

### 目录结构

```text
cloud_pet/
├── assets/                 # README 用的 Banner（SVG）
├── docs/                   # PRD、架构评审、实现设计（不要手改）
├── scripts/                # setup.sh、check.sh、合规检查与词表
├── .github/workflows/ci.yml
├── backend/                # FastAPI 服务端
│   ├── alembic/            # 迁移脚本
│   ├── app/                # api / services / models / schemas / core / db / content
│   ├── tests/              # pytest 测试（临时 SQLite）
│   └── .env.example
└── frontend/               # uni-app H5 客户端
    ├── src/                # pages / components / stores / api / utils / types / styles
    ├── tests/              # Vitest 测试
    └── .env.development
```

设计依据：`docs/03-框架阶段实现设计与任务列表.md`（目录、数据模型、接口与验收）；
规则冲突时以 `docs/01-PRD-萌界-产品需求文档.md` v1.1 为准。

### 环境要求

- Node.js >= 20、npm >= 10（已在 Node 22 / npm 10 验证）
- Python >= 3.13（已在 3.13 验证）
- Git Bash（Windows 下运行 `.sh` 脚本；脚本固定 LF 换行）

注意：本机裸 `pip` 可能指向另一个 Python 版本，请一律使用
`backend/.venv/Scripts/python.exe -m ...`。

### 常用命令

```bash
# 全部检查（提交前运行）
bash scripts/check.sh

# 后端
cd backend
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe -m ruff format --check .
.venv/Scripts/python.exe -m pytest
.venv/Scripts/python.exe -m alembic upgrade head
.venv/Scripts/python.exe -m alembic downgrade base

# 前端
cd frontend
npm run lint
npm run type-check
npm run test
npm run build:h5

# 仅合规检查
python scripts/compliance/check_compliance.py
```

### 合规检查说明

`scripts/compliance/check_compliance.py` 使用 Python 标准库：

- 扫描 `frontend/package.json`、`package-lock.json`、`backend/requirements*.txt`、
  `backend/pyproject.toml` 中的依赖名，命中支付类词表即失败；
- 扫描 `frontend/src/**` 与 `backend/app/**` 的用户可见文案，命中金融字样即失败；
- 排除 `docs/`、`tests/`、`scripts/`、README 与测试文件；
- 词表在 `scripts/compliance/*.txt`，误报写入 `allowlist.txt`。

词表当前按设计文档默认值配置，是否保留「存款」「钱包」等词待法务确认。

### 常见问题

| 问题 | 处理 |
|---|---|
| `alembic upgrade head` 报 GBK 解码错误 | `alembic.ini` 已改为纯 ASCII；不要在里面写中文注释 |
| `npm install` 拉不到包 | 使用 `npm install --registry=https://registry.npmmirror.com` 后重试 |
| 前端接口请求失败 | 确认后端已启动，且 `frontend/.env.development` 的 `VITE_API_BASE_URL` 指向它 |
| 想重置本地数据 | 停止后端，删除 `backend/dev.db`，重新执行 `alembic upgrade head` |
| 控制台出现 Sass legacy API 警告 | uni-app 构建链路的提示，不影响构建结果 |
