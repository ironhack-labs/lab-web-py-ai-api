
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

import config
from models.usuario import UsuarioInDB

# ─── PARCHE DE COMPATIBILIDAD FORZADO ─────────────────────────────────────────
# Evita el error 'ValueError: password cannot be longer than 72 bytes' en Python moderno
import logging
logging.getLogger("passlib").setLevel(logging.ERROR)
pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")
# ──────────────────────────────────────────────────────────────────────────────


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://127.0.0.1:8000/auth/login")


# ─── Hashing ─────────────────────────────────────────────────────────────────

def hashear_password(plain: str) -> str:
    """Convierte texto plano a un hash seguro."""
    return pwd_context.hash(plain)


def verificar_password(plain: str, hashed: str) -> bool:
    """Verifica una contraseña contra su hash."""
    return pwd_context.verify(plain, hashed)


# ─── JWT ─────────────────────────────────────────────────────────────────────

def crear_token(datos: dict) -> str:
    """Crea un JWT firmado con HS256."""
    payload = datos.copy()
    expira = datetime.now(timezone.utc) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload["exp"] = expira

    return jwt.encode(payload, config.SECRET_KEY, algorithm=config.ALGORITHM)


def decodificar_token(token: str) -> dict:
    """Decodifica y verifica un JWT."""
    try:
        return jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "Token inválido o expirado",
                "sugerencia": "Obtén un nuevo token con POST /auth/login",
                "codigo": "INVALID_TOKEN",
            },
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


# ─── Dependencia de autenticación ─────────────────────────────────────────────

def obtener_usuario_actual(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> UsuarioInDB:
    """Dependencia que extrae el usuario desde el JWT apuntando a main.py."""
    import main

    payload = decodificar_token(token)
    email: str | None = payload.get("sub")

    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token no contiene identificador de usuario",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_dict = next((u for u in main.usuarios_db.values() if u["email"] == email), None)
    
    if user_dict is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El usuario del token ya no existe",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    return UsuarioInDB(**user_dict)