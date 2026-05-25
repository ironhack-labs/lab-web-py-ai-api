from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from auth.jwt import crear_token, hashear_password, verificar_password
from config import usuarios_db, contadores
from models.usuario import UsuarioRegistro, UsuarioLogin, UsuarioPublico, Token

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/registro", response_model=UsuarioPublico, status_code=status.HTTP_201_CREATED)
def registrar_usuario(datos: UsuarioRegistro):
    for usuario in usuarios_db.values():
        if usuario["email"] == datos.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe un usuario con ese email"
            )

    contadores["usuarios"] += 1
    usuario_id = contadores["usuarios"]

    nuevo_usuario = {
        "id": usuario_id,
        "email": datos.email,
        "password_hash": hashear_password(datos.password)
    }

    usuarios_db[usuario_id] = nuevo_usuario

    return {
        "id": usuario_id,
        "email": datos.email
    }


@router.post("/login", response_model=Token)
def login(datos: OAuth2PasswordRequestForm = Depends()):
    usuario_encontrado = None

    for usuario in usuarios_db.values():
        if usuario["email"] == datos.username:
            usuario_encontrado = usuario
            break

    if usuario_encontrado is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )

    password_correcta = verificar_password(
        datos.password,
        usuario_encontrado["password_hash"]
    )

    if not password_correcta:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )

    token = crear_token({
        "sub": str(usuario_encontrado["id"]),
        "email": usuario_encontrado["email"]
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }