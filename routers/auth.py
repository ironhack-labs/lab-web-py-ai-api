from fastapi import APIRouter, HTTPException, status, Depends
from models.usuario import UsuarioRegistro, UsuarioLogin, UsuarioSalida
from auth.jwt import obtener_password_hash, verificar_password, crear_token_acceso
from datetime import timedelta

router = APIRouter(prefix="/auth", tags=["Autenticación"])

# Base de datos simulada en memoria
usuarios_db = []
id_contador = 1

@router.post("/registro", response_model=UsuarioSalida, status_code=status.HTTP_201_CREATED)
def registrar_usuario(usuario: UsuarioRegistro):
    global id_contador
    
    # Validar si el usuario ya existe
    for u in usuarios_db:
        if u["email"] == usuario.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El correo electrónico ya está registrado."
            )
    
    # Cifrar contraseña y guardar registro
    password_encriptada = obtener_password_hash(usuario.password)
    nuevo_usuario = {
        "id": id_contador,
        "email": usuario.email,
        "password_hash": password_encriptada
    }
    
    usuarios_db.append(nuevo_usuario)
    id_contador += 1
    
    return nuevo_usuario

@router.post("/login")
def login_usuario(usuario: UsuarioLogin):
    usuario_encontrado = None
    
    # Buscar usuario por email
    for u in usuarios_db:
        if u["email"] == usuario.email:
            usuario_encontrado = u
            break
            
    # Validar credenciales
    if not usuario_encontrado or not verificar_password(usuario.password, usuario_encontrado["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Generar y retornar token JWT
    token_data = {"sub": usuario_encontrado["email"]}
    access_token = crear_token_acceso(data=token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }