from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from config import settings

# 1. Cifrado de contraseñas con bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 2. De dónde saca FastAPI el Token 
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# --- Utilidad para Contraseñas ---
def obtener_password_hash(password: str) -> str:
    """Convierte la contraseña en texto plano a un hash seguro."""
    return pwd_context.hash(password)

def verificar_password(plain_password: str, hashed_password: str) -> bool:
    """Compara la contraseña ingresada con el hash guardado."""
    return pwd_context.verify(plain_password, hashed_password)

# --- Utilidad para JWT ---
def crear_token_acceso(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Genera un token JWT firmado con nuestra clave secreta."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Fecha de expiración token (payload)
    to_encode.update({"exp": expire})
    
    # Firma clave secreta
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

# --- Dependencia / Middleware para Proteger Rutas ---
def obtener_usuario_actual(token: str = Depends(oauth2_scheme)) -> str:
    """
    Middleware que intercepta las peticiones, extrae el token JWT,
    lo valida y devuelve el email del usuario autenticado.
    """
    exception_credenciales = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales o el token ha expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Desencriptación y validción de la firma del token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        
        if email is None:
            raise exception_credenciales
        return email 
        
    except JWTError:
        raise exception_credenciales