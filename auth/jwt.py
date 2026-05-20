# Lógica central de autenticación JWT.
# Expone funciones para crear tokens, verificarlos y obtener el usuario actual.
# Es usado por los routers para proteger endpoints.

from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

# Le dice a FastAPI dónde está el endpoint de login para pedir el token
# Aparece en /docs como un botón "Authorize"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ─────────────────────────────────────────────
# Crear un token JWT
# Recibe los datos a codificar (normalmente el email del usuario)
# y devuelve el token firmado como string
# ─────────────────────────────────────────────
def crear_token(datos: dict) -> str:
    payload = datos.copy()

    # Calculamos cuándo expira el token
    expiracion = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload.update({"exp": expiracion})

    # Firmamos el token con nuestra SECRET_KEY
    # Sin la clave correcta, nadie puede falsificar un token válido
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ─────────────────────────────────────────────
# Verificar un token JWT
# Decodifica y valida el token — lanza 401 si es inválido o expirado
# ─────────────────────────────────────────────
def verificar_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")  # "sub" es el campo estándar JWT para el sujeto

        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido — sin sujeto",
                headers={"WWW-Authenticate": "Bearer"}
            )

        return {"email": email}

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"}
        )


# ─────────────────────────────────────────────
# Dependencia FastAPI — obtener usuario actual
# Se inyecta en los endpoints protegidos con Depends()
# Extrae y verifica el token del header Authorization automáticamente
# ─────────────────────────────────────────────
def get_usuario_actual(token: str = Depends(oauth2_scheme)) -> dict:
    return verificar_token(token)