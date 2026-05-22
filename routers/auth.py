from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

import main
# Corregimos la ruta de importación a 'schemas' en lugar de 'models'
from models.usuario import UsuarioCreate, UsuarioResponse, Token
from auth.jwt import hashear_password, verificar_password, crear_token

# SOLUCIÓN: Dejamos el prefix vacío porque ya se lo pone el main.py
router = APIRouter(tags=["Autenticación"])


@router.post("/register", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def registrar_usuario(usuario_in: UsuarioCreate):
    """
    Registra un nuevo usuario en el sistema.
    """
    email_existe = any(u["email"] == usuario_in.email for u in main.usuarios_db.values())
    if email_existe:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )
    
    nuevo_id = len(main.usuarios_db) + 1
    
    hashed_password = hashear_password(usuario_in.password)
    nuevo_usuario_dict = {
        "id": nuevo_id,
        "nombre": usuario_in.nombre,
        "email": usuario_in.email,
        "hashed_password": hashed_password
    }
    
    main.usuarios_db[nuevo_id] = nuevo_usuario_dict
    
    return nuevo_usuario_dict


@router.post("/login", response_model=Token)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    """
    Autentica un usuario y devuelve un token de acceso JWT.
    """
    usuario_dict = next(
        (u for u in main.usuarios_db.values() if u["email"] == form_data.username), 
        None
    )
    
    if not usuario_dict or not verificar_password(form_data.password, usuario_dict["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = crear_token(datos={"sub": usuario_dict["email"]})
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }