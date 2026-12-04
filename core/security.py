from datetime import datetime, timedelta, timezone

import bcrypt
from jwt import encode

from core.config import settings


def obtener_hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def crear_access_token(subject: str) -> str:
    expiration = datetime.now(timezone.utc) + timedelta(minutes=30)
    return encode(
        {"sub": subject, "exp": expiration},
        settings.SECRET_KEY,
        algorithm="HS256",
    )
