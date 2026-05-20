from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth.jwt import crear_token, hash_password, verificar_password, verificar_token
from models.usuario import UsuarioCreate, UsuarioLogin

router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer()

USUARIOS_DB: dict = {}


def obtener_usuario_actual(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    payload = verificar_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")
    usuario_id = payload["sub"]
    usuario = USUARIOS_DB.get(usuario_id)
    if not usuario:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")
    return usuario


@router.post("/registro")
def registro(usuario_data: UsuarioCreate):
    import uuid
    from datetime import datetime

    for u in USUARIOS_DB.values():
        if u["email"] == usuario_data.email:
            raise HTTPException(status_code=400, detail="Email ya registrado")

    usuario_id = str(uuid.uuid4())
    USUARIOS_DB[usuario_id] = {
        "id": usuario_id,
        "email": usuario_data.email,
        "password": hash_password(usuario_data.password),
        "creado_en": datetime.utcnow().isoformat(),
    }
    token = crear_token(usuario_id, usuario_data.email)
    return {"access_token": token, "token_type": "bearer", "usuario": USUARIOS_DB[usuario_id]}


@router.post("/login")
def login(login_data: UsuarioLogin):
    for usuario in USUARIOS_DB.values():
        if usuario["email"] == login_data.email and verificar_password(login_data.password, usuario["password"]):
            token = crear_token(usuario["id"], usuario["email"])
            return {"access_token": token, "token_type": "bearer"}

    raise HTTPException(status_code=401, detail="Credenciales inválidas")
