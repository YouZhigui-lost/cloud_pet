"""应用配置：所有环境变量集中在这里读取与校验。

原则：
- 真实密钥只存在于 `.env` 或部署平台的密钥配置中，代码与文档中只放占位值；
- `ENV=production` 时强制使用 PostgreSQL 并禁止通配 CORS，避免误把本地配置带上生产。
"""

from functools import lru_cache
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

EnvName = Literal["development", "test", "production"]

DEFAULT_CORS_ORIGINS = "http://127.0.0.1:5173,http://localhost:5173"
DEFAULT_DATABASE_URL = "sqlite:///./dev.db"


class Settings(BaseSettings):
    """全局配置。字段名与环境变量名一一对应（大小写不敏感）。"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "mengora-backend"
    app_version: str = "0.1.0"

    env: EnvName = "development"
    database_url: str = DEFAULT_DATABASE_URL
    cors_origins: str = DEFAULT_CORS_ORIGINS
    token_ttl_days: int = 30
    # 一个账号最多允许的宠物数量（PRD 5.6），第 2 只只能由账号合并流程产生
    max_pets_per_user: int = 2
    host: str = "127.0.0.1"
    port: int = 8000

    @model_validator(mode="after")
    def _validate_production(self) -> "Settings":
        """生产环境的强制校验：禁止 SQLite、禁止通配 CORS。"""
        if self.env == "production":
            if self.database_url.startswith("sqlite"):
                raise ValueError(
                    "生产环境（ENV=production）禁止使用 SQLite，请设置 PostgreSQL 的 DATABASE_URL"
                )
            if "*" in self.cors_origin_list:
                raise ValueError("生产环境（ENV=production）禁止使用通配 CORS '*'")
        if self.token_ttl_days <= 0:
            raise ValueError("TOKEN_TTL_DAYS 必须大于 0")
        if self.max_pets_per_user < 1:
            raise ValueError("MAX_PETS_PER_USER 必须大于等于 1")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        """把逗号分隔的 CORS_ORIGINS 解析为去空白的列表。"""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    """返回进程级单例配置。"""
    return Settings()
