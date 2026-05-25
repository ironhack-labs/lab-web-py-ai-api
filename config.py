from dotenv import load_dotenv
import os

load_dotenv()


class Settings:
    secret_key: str = os.getenv("SECRET_KEY", "mi-clave-super-secreta-cambiar-en-produccion")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    port: int = int(os.getenv("PORT", "8000"))


settings = Settings()
