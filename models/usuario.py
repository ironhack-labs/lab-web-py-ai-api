# Modelos Pydantic para el dominio de usuarios.
# Separa lo que recibe la API de lo que devuelve — nunca exponemos la contraseña.

from pydantic import BaseModel, EmailStr

# Lo que recibe el endpoint de registro y login
class UsuarioEntrada(BaseModel):
    email: EmailStr        # Pydantic valida que sea un email real automáticamente
    password: str

# Lo que devuelve la API — nunca incluimos password ni su hash
class UsuarioSalida(BaseModel):
    id: int
    email: EmailStr

# Lo que se almacena internamente — incluye el hash de la contraseña
# Nunca se devuelve directamente al cliente
class UsuarioDB(BaseModel):
    id: int
    email: EmailStr
    password_hash: str     # nunca guardamos la contraseña en texto plano