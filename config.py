import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "clave-dev-cambiar")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
PORT = int(os.getenv("PORT", 8000))

usuarios_db = {}
notas_db = {}
historial_chat_db = {}

contadores = {
    "usuarios": 0,
    "notas": 0
}