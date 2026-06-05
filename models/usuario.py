# models/usuario.py
from pydantic import BaseModel, EmailStr

class UsuarioRegistro(BaseModel):
    email: EmailStr
    password: str
    nombre: str

class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str

class UsuarioEnDB(BaseModel):
    id: int
    email: EmailStr
    nombre: str
    hashed_password: str