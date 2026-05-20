from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "clave-por-defecto")
PORT = int(os.getenv("PORT", 8000))
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30