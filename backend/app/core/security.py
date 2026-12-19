"""令牌安全：不透明令牌的生成、哈希与校验。

- 生成：`secrets.token_urlsafe(48)`，随机串只下发给客户端一次；
- 存储：数据库只保存 SHA-256 哈希（`auth_tokens.token_hash`）；
- 校验：按哈希查找令牌记录，再用常量时间比较确认，避免时序侧信道。
"""

import hashlib
import hmac
import secrets

TOKEN_BYTES = 48
"""随机字节数：token_urlsafe(48) 生成 64 位字符。"""


def generate_token() -> str:
    """生成一个新的不透明令牌（明文）。"""
    return secrets.token_urlsafe(TOKEN_BYTES)


def hash_token(token: str) -> str:
    """计算令牌的 SHA-256 十六进制哈希（64 位字符，与列长度一致）。"""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_token(token: str, token_hash: str) -> bool:
    """常量时间比较，令牌是否与存储的哈希匹配。"""
    return hmac.compare_digest(hash_token(token), token_hash)
