# auth/jwt.py
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, Header, Depends
from typing import Annotated

# Importamos las variables de configuración que creaste antes
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

# Configuramos el encriptador de contraseñas (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hashear_password(password: str) -> str:
    """Convierte una contraseña plana en un hash seguro"""
    return pwd_context.hash(password)

def verificar_password(password: str, hashed: str) -> bool:
    """Comprueba si la contraseña plana coincide con el hash guardado"""
    return pwd_context.verify(password, hashed)

def crear_token(datos: dict) -> str:
    """Genera un JWT válido con fecha de caducidad"""
    payload = datos.copy()
    expira = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload["exp"] = expira # 'exp' es un estándar de JWT para la expiración
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# --- EL PORTERO (NUESTRA DEPENDENCIA FASTAPI) ---
def verificar_token(authorization: Annotated[str | None, Header()] = None):
    """
    Lee la cabecera Authorization, extrae el token y lo valida.
    Si algo falla, lanza un 401. Si tiene éxito, devuelve los datos del usuario.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token requerido o formato inválido")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        # Decodificamos el token usando nuestra clave secreta
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        usuario_id: str = payload.get("sub") # 'sub' (subject) suele guardar el ID
        
        if usuario_id is None:
            raise HTTPException(status_code=401, detail="Token inválido")
            
        return {"usuario_id": int(usuario_id), "email": payload.get("email")}
        
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")