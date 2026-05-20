from pydantic import BaseModel, EmailStr

class UsuarioBase(BaseModel):
    email: EmailStr

# datos al registrarse
class UsuarioRegistro(UsuarioBase):
    password: str

# datos al hacer login
class UsuarioLogin(UsuarioBase):
    password: str

# datos al salir
class UsuarioSalida(UsuarioBase):
    id: int

    class Config:
        from_attributes = True