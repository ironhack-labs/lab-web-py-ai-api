# Lee las variables de entorno del archivo .env y las expone
# como un objeto de configuración accesible desde cualquier módulo.

from dotenv import load_dotenv
import os

# Carga las variables del archivo .env al entorno del proceso
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "clave-por-defecto-cambiar-en-produccion")
PORT = int(os.getenv("PORT", 8000))

# Configuración del algoritmo JWT
# HS256 es el estándar más común para APIs — simétrico, rápido y suficiente
ALGORITHM = "HS256"

# Tiempo de expiración del token en minutos
# 30 minutos es un balance entre seguridad y comodidad
ACCESS_TOKEN_EXPIRE_MINUTES = 30