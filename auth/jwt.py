from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, usuarios_db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def normalizar_password(password: str) -> str:
    return password[:72]


def hashear_password(password: str) -> str:
    return pwd_context.hash(normalizar_password(password))


def verificar_password(password_plano: str, password_hash: str) -> bool:
    return pwd_context.verify(normalizar_password(password_plano), password_hash)


def crear_token(data: dict) -> str:
    datos_token = data.copy()

    expiracion = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    datos_token.update({"exp": expiracion})

    return jwt.encode(datos_token, SECRET_KEY, algorithm=ALGORITHM)


def obtener_usuario_actual(token: str = Depends(oauth2_scheme)):
    credenciales_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        usuario_id = payload.get("sub")

        if usuario_id is None:
            raise credenciales_error

        usuario_id = int(usuario_id)

    except JWTError:
        raise credenciales_error

    usuario = usuarios_db.get(usuario_id)

    if usuario is None:
        raise credenciales_error

    return usuario