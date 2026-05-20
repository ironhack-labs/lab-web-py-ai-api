import os
from dotenv import load_dotenv

# Cargamos las variables del archivo .env
load_dotenv()

class Settings:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "clave-secreta-por-defecto")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # El token expirará en 30 minutos

settings = Settings()