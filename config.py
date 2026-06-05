# config.py
import os
from dotenv import load_dotenv

# Carga las variables del archivo .env si existe
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "mi-clave-super-secreta-cambiar-en-produccion")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60