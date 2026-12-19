"""业务逻辑层（服务）。

分层约定（设计文档 9.4）：`api`（参数解析与响应）→ `services`（业务规则与事务）→ `models`；
一个请求一个事务，在 services 内 commit；业务错误抛 `AppError`。

框架阶段只实现账号与宠物；后续模块的落位见同目录 `README.md`。
"""
