# routers/auth.py
from fastapi import APIRouter, HTTPException
from models.usuario import UsuarioRegistro, UsuarioLogin, UsuarioEnDB
from auth.jwt import hashear_password, verificar_password, crear_token

# Creamos un "mini-servidor" de rutas dedicado solo a la autenticación
router = APIRouter(prefix="/auth", tags=["Autenticación"])

# Simulamos una base de datos en la memoria RAM
usuarios_db = {}
contador_usuarios = 1

@router.post("/registro")
def registrar_usuario(usuario: UsuarioRegistro):
    global contador_usuarios
    
    # 1. Comprobar si el email ya existe
    if usuario.email in usuarios_db:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    # 2. Guardar usuario con contraseña encriptada
    nuevo_usuario = UsuarioEnDB(
        id=contador_usuarios,
        email=usuario.email,
        nombre=usuario.nombre,
        hashed_password=hashear_password(usuario.password)
    )
    usuarios_db[usuario.email] = nuevo_usuario
    contador_usuarios += 1
    
    return {"ok": True, "mensaje": "Usuario registrado con éxito"}

@router.post("/login")
def login(usuario: UsuarioLogin):
    # 1. Buscar al usuario
    user_db = usuarios_db.get(usuario.email)
    
    # 2. Verificar que existe y que la contraseña coincide
    if not user_db or not verificar_password(usuario.password, user_db.hashed_password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    
    # 3. Crear el "billete de entrada" (JWT)
    token = crear_token({"sub": str(user_db.id), "email": user_db.email})
    
    return {
        "ok": True, 
        "access_token": token, 
        "token_type": "bearer",
        "usuario_id": user_db.id
    }