# Endpoints de autenticación — registro y login.
# Son los únicos endpoints públicos de la API (no requieren JWT).

from fastapi import APIRouter, HTTPException, status
from passlib.context import CryptContext

from models.usuario import UsuarioEntrada, UsuarioSalida, UsuarioDB
from auth.jwt import crear_token

import database
from database import usuarios_db

router = APIRouter()

# Configuración del hashing de contraseñas
# bcrypt es el algoritmo recomendado — lento por diseño para dificultar ataques
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# "Base de datos" de usuarios en memoria



# ─────────────────────────────────────────────
# Funciones auxiliares
# ─────────────────────────────────────────────

def hashear_password(password: str) -> str:
    """Convierte una contraseña en texto plano a su hash bcrypt."""
    return pwd_context.hash(password)

def verificar_password(password: str, password_hash: str) -> bool:
    """Compara una contraseña en texto plano con su hash almacenado."""
    return pwd_context.verify(password, password_hash)

def buscar_usuario_por_email(email: str):
    """Devuelve el usuario con ese email o None si no existe."""
    return next((u for u in usuarios_db if u["email"] == email), None)


# ─────────────────────────────────────────────
# POST /auth/registro
# Crea un nuevo usuario — falla si el email ya está registrado.
# Nunca almacena ni devuelve la contraseña en texto plano.
# ─────────────────────────────────────────────
@router.post("/registro", response_model=UsuarioSalida, status_code=201)
def registro(datos: UsuarioEntrada):
  
    # Evitamos emails duplicados
    if buscar_usuario_por_email(datos.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )

    nuevo_usuario = {
        "id": database.usuarios_contador,
        "email": datos.email,
        "password_hash": hashear_password(datos.password)  # nunca guardamos el texto plano
    }

    usuarios_db.append(nuevo_usuario)
    database.usuarios_contador += 1

    return nuevo_usuario


# ─────────────────────────────────────────────
# POST /auth/login
# Verifica credenciales y devuelve un token JWT.
# El token se usará en el header Authorization de las peticiones protegidas.
# ─────────────────────────────────────────────
@router.post("/login")
def login(datos: UsuarioEntrada):

    # Buscamos el usuario por email
    usuario = buscar_usuario_por_email(datos.email)

    # Verificamos contraseña — el mensaje es genérico a propósito
    # no queremos revelar si el email existe o no
    if not usuario or not verificar_password(datos.password, usuario["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Creamos el token con el email como sujeto ("sub")
    token = crear_token({"sub": usuario["email"]})

    # Formato estándar OAuth2 para la respuesta del login
    return {
        "access_token": token,
        "token_type": "bearer"
    }