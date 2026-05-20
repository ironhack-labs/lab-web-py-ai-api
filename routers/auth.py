from fastapi import APIRouter, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends
from models.usuario import UsuarioRegistro, UsuarioSalida
from auth.jwt import crear_token
from passlib.context import CryptContext

router = APIRouter(prefix="/auth")

pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

usuarios = []
contador_id = 1

def buscar_usuario_por_email(email: str):
    for u in usuarios:
        if u["email"] == email:
            return u
    return None

@router.post("/registro", status_code=201)
def registro(usuario: UsuarioRegistro):
    global contador_id
    if buscar_usuario_por_email(usuario.email):
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    nuevo = {
        "id": contador_id,
        "nombre": usuario.nombre,
        "email": usuario.email,
        "password": pwd_context.hash(usuario.password)
    }
    usuarios.append(nuevo)
    contador_id += 1
    return {"id": nuevo["id"], "nombre": nuevo["nombre"], "email": nuevo["email"]}

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    usuario = buscar_usuario_por_email(form_data.username)
    if not usuario or not pwd_context.verify(form_data.password, usuario["password"]):
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    token = crear_token({"sub": usuario["email"]})
    return {"access_token": token, "token_type": "bearer"}