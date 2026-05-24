from fastapi import APIRouter, HTTPException
from models.usuario import UsuarioRegistro
from auth.jwt import hash_password
from models.usuario import UsuarioLogin
from auth.jwt import verify_password, create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

usuarios_db = []


@router.post("/registro")
def registro(usuario: UsuarioRegistro):

    # comprobar si existe email
    for user in usuarios_db:
        if user["email"] == usuario.email:
            raise HTTPException(
                status_code=400,
                detail="El email ya está registrado"
            )

    nuevo_usuario = {
        "id": len(usuarios_db) + 1,
        "email": usuario.email,
        "password": hash_password(usuario.password)
    }

    usuarios_db.append(nuevo_usuario)

    return {
        "mensaje": "Usuario registrado correctamente",
        "usuario": {
            "id": nuevo_usuario["id"],
            "email": nuevo_usuario["email"]
        }
    }

@router.post("/login")
def login(usuario: UsuarioLogin):

    usuario_encontrado = None

    for user in usuarios_db:
        if user["email"] == usuario.email:
            usuario_encontrado = user
            break

    if not usuario_encontrado:
        raise HTTPException(
            status_code=401,
            detail="Credenciales incorrectas"
        )

    password_correcta = verify_password(
        usuario.password,
        usuario_encontrado["password"]
    )

    if not password_correcta:
        raise HTTPException(
            status_code=401,
            detail="Credenciales incorrectas"
        )

    token = create_access_token({
        "sub": usuario_encontrado["email"]
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }