from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class NotaCreate(BaseModel):
    titulo: str
    contenido: str


class NotaUpdate(BaseModel):
    titulo: Optional[str] = None
    contenido: Optional[str] = None


class NotaResponse(BaseModel):
    id: str
    titulo: str
    contenido: str
    usuario_id: str
    fecha_creacion: datetime
    fecha_actualizacion: datetime


class ChatMensaje(BaseModel):
    mensaje: str
    session_id: Optional[str] = None
