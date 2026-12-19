# 参与贡献 · 萌界 Mengora

谢谢你想把萌界做得更好！本项目处于框架阶段，很多位置是刻意留白的——这正好意味着
**第一贡献者的空间很大**。不用等「功能做完」才来，现在就可以参与。

## 先读什么

| 想做的事 | 先看 |
|---|---|
| 了解产品是什么 | [README.md](README.md)、[PRD v1.1](docs/01-PRD-萌界-产品需求文档.md) |
| 了解接口与目录约定 | [框架阶段实现设计](docs/03-框架阶段实现设计与任务列表.md) |
| 改前端 | [frontend/README.md](frontend/README.md) |
| 改后端 | [backend/README.md](backend/README.md) |
| 提到钱/资金相关玩法 | PRD 第 6 章与 `scripts/compliance/forbidden_words.txt` |

## 开发环境准备

需要 Node.js >= 20、npm >= 10、Python >= 3.13；Windows 下用 Git Bash 运行 `.sh`。

```bash
# 在仓库根目录：装依赖、生成 .env、建库迁移
bash scripts/setup.sh

# 启动服务
cd backend && .venv/Scripts/python.exe -m uvicorn app.main:app --reload --port 8000
cd frontend && npm run dev:h5
```

注意：本机裸 `pip` 可能指向别的 Python，请用 `backend/.venv/Scripts/python.exe -m pip ...`。
不要提交 `.env`、`*.db`、`.venv`、`node_modules`、`dist/`。

## 分支命名

从 `main` 切出短小分支，用英文短横线命名：

| 类型 | 示例 |
|---|---|
| `feat/` | `feat/pet-room-page` |
| `fix/` | `fix/token-expiry-check` |
| `test/` | `test/pet-api-cases` |
| `docs/` | `docs/api-examples` |
| `refactor/` 或 `chore/` | `chore/ci-cache` |

一个 PR 尽量只做一件事；改动大时先开 issue 讨论，避免白做。

## 提交前必须做的事

```bash
bash scripts/check.sh
```

它会依次跑：合规扫描（依赖黑名单 + 文案关键词）→ 后端 `ruff check` /
`ruff format --check` / `pytest` → 前端 `lint` / `type-check` / `Vitest`。
CI 跑的是同一套检查，所以本地通过基本就能过。

- 新增用户可见文案时，后端下发的放 `backend/app/content/`，前端的放页面或 `src/config/`；
  命中合规词表时先改文案，确需豁免才在 `allowlist.txt` 写明原因。
- 新增数据库表时，先改模型，再生成迁移并在 SQLite 上跑测试；迁移文件不要手写破坏兼容的 SQL。
- 新增接口时，按 `api → services → models` 分层，并补 pytest。

提交信息推荐 Conventional Commits：`feat(pets): 支持切换当前宠物`、
`docs: 补充快速开始步骤`、`fix(auth): 修正过期令牌判断`。

## Pull Request 描述模板

```markdown
## 背景
解决了什么问题 / 关联 issue（如 closes #12）

## 改动
- 改动点 1
- 改动点 2

## 验证
- [ ] bash scripts/check.sh 通过
- [ ] 手动验证了什么链路（接口 / 页面）

## 截图或接口示例
（可选；没有真实截图就写「暂无」，不要放编造的图片）

## 待讨论
（可选）
```

## 问题反馈模板

```markdown
## 环境
系统 / Node / Python 版本，是否按 scripts/setup.sh 安装

## 复现步骤
1. ...
2. ...

## 期望与实际
期望：...
实际：...

## 日志
粘贴相关报错（先移除 .env 中的任何真实密钥）
```

## 适合新手的切入点

1. **写一个前端页面**：把 `pages/index` 的创建宠物表单做得更好用，补表单校验与空态。
2. **补接口测试**：给 `test_pets.py` / `test_users.py` 增加边界用例（非法字段、归属校验）。
3. **补文案库**：为宠物回应、日记模板准备 JSON 文案，并跑合规检查。
4. **完善文档**：给 `docs/04-框架阶段验收报告.md` 补充实测记录，或给接口加 curl 示例。
5. **把待确认问题变成 issue**：PRD 第 13 章列了不少待拍板问题，整理清楚就是贡献。

## 行为准则

参与即表示同意 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。请友善、克制、尊重不同背景的
贡献者；遇到不当行为按其中的举报渠道反馈。

## 许可

提交即表示你同意自己的贡献按本项目 [Apache-2.0 许可证](LICENSE) 发布。
