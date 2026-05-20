from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class NotaCreate(BaseModel):
    titulo: str
    contenido: str


class NotaUpdate(BaseModel):
    titulo: Optional[str] = None
    contenido: Optional[str] = None


class NotaRespuesta(BaseModel):
    id: str
    titulo: str
    contenido: str
    usuario_id: str
    creado_en: datetime
    actualizado_en: datetime
