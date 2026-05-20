from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NotaEntrada(BaseModel):
    titulo: str
    contenido: str

class NotaActualizacion(BaseModel):
    titulo: Optional[str] = None
    contenido: Optional[str] = None

class NotaSalida(BaseModel):
    id: int
    titulo: str
    contenido: str
    usuario_id: int
    creada_en: datetime
    actualizada_en: Optional[datetime] = None