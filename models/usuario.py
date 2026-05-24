from pydantic import BaseModel, EmailStr


class UsuarioRegistro(BaseModel):
    email: EmailStr
    password: str


class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str


class Usuario(BaseModel):
    id: int
    email: EmailStr