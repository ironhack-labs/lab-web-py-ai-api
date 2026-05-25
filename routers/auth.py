import uuid
from fastapi import APIRouter, HTTPException, status
from passlib.context import CryptContext
from models.usuario import UsuarioRegistro, UsuarioLogin, UsuarioResponse, Token
from auth.jwt import crear_token
import database

router = APIRouter(prefix="/auth", tags=["Autenticación"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/registro", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def registro(usuario: UsuarioRegistro):
    if usuario.email in database.usuarios_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado",
        )
    usuario_id = str(uuid.uuid4())
    database.usuarios_db[usuario.email] = {
        "id": usuario_id,
        "nombre": usuario.nombre,
        "email": usuario.email,
        "password_hash": pwd_context.hash(usuario.password),
    }
    return UsuarioResponse(id=usuario_id, nombre=usuario.nombre, email=usuario.email)


@router.post("/login", response_model=Token)
def login(credenciales: UsuarioLogin):
    usuario = database.usuarios_db.get(credenciales.email)
    if not usuario or not pwd_context.verify(credenciales.password, usuario["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
        )
    token = crear_token({"sub": usuario["email"], "id": usuario["id"], "nombre": usuario["nombre"]})
    return Token(access_token=token)
