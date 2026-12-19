# 后续模块的服务层落位

框架阶段只实现账号与宠物。后续模块按设计文档第 8.2 节落到本目录：

| 功能 | 服务文件 | 依赖模型 / 数据 |
|---|---|---|
| 捏宠部件校验 | `pet_service.py`（扩展） | `pets`、`content/pet_parts.json` |
| 照顾动作与离线结算 | `care_service.py`、`settle.py` | `pet_states`、`care_logs`、`content/numeric_config.json` |
| 宠物回应 | `content_service.py` | `content/pet_replies.json` |
| 萌币、背包、超市 | `coin_service.py`、`shop_service.py` | `coin_ledger`、`inventories`、`items` |
| 云医院 | `hospital_service.py` | `pet_states`、`coin_ledger` |
| 每日任务 | `task_service.py` | `task_defs`、`task_progress`、`care_logs` |
| 储蓄罐 | `saving_service.py` | `saving_goals`、`saving_records`、`user_badges` |
| 徽章 | `badge_service.py` | `badges`、`user_badges` |
| 日记 | `diary_service.py` | `diary_entries`、`care_logs` |
| 海报与分享 | `share_service.py` | `content/poster_templates.json` |
| 登录、合并、注销 | `auth_service.py`（扩展）、`account_merge_service.py`、`account_delete_service.py` | `auth_identities`、`users`、`pets` |
| 埋点与报表 | `event_service.py`、`report_queries.py` | `event_logs` |
| 配置下发 | `content_service.py` | `app/content/*.json` |

约定：`api` → `services` → `models`，不新增 repository 层；
一个请求一个事务，在 `services` 内 `commit`；业务错误统一抛 `AppError`。
