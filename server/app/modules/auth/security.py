"""密码、会话令牌和单进程登录限速。密码计算仅在线程池中执行。"""

import hashlib
import secrets
from collections import OrderedDict
from threading import BoundedSemaphore, Lock
from time import monotonic

from app.shared.errors import DomainError

_hash_slots = BoundedSemaphore(2)
_attempts = OrderedDict()
_lock = Lock()
WINDOW = 300
MAX_ATTEMPTS = 8


def check_attempts(key: str):
    with _lock:
        now = monotonic()
        count, until = _attempts.pop(key, (0, now + WINDOW))
        if until <= now:
            count, until = 0, now + WINDOW
        _attempts[key] = (count + 1, until)
        if len(_attempts) > 2048:
            _attempts.popitem(last=False)
        if count >= MAX_ATTEMPTS:
            raise DomainError("尝试次数过多，请稍后再试", 429)


def clear_attempts(key: str):
    with _lock:
        _attempts.pop(key, None)


def digest(token: str):
    return hashlib.sha256(token.encode()).hexdigest()


def hash_password(password: str, salt: str | None = None):
    if not password.strip():
        raise DomainError("密码不能只包含空格")
    salt = salt or secrets.token_hex(16)
    with _hash_slots:
        key = hashlib.scrypt(
            password.encode(), salt=bytes.fromhex(salt), n=2**15, r=8, p=3, maxmem=64 * 1024 * 1024
        )
    return f"scrypt-15-8-3${salt}${key.hex()}"


def matches(password: str, stored: str | None):
    # 未知账号也计算一次，避免仅从响应耗时判断账号是否已注册。
    salt = stored.split("$")[1] if stored else secrets.token_hex(16)
    return secrets.compare_digest(hash_password(password, salt), stored or "")
