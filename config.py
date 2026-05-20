from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "mi-clave-super-secreta-cambiar-en-produccion"
    PORT: int = 8000

    class Config:
        env_file = ".env"


settings = Settings()
