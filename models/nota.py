# models/nota.py
from pydantic import BaseModel
from datetime import datetime

class NotaBase(BaseModel):
    titulo: str
    contenido: str

class NotaCrear(NotaBase):
    pass

class NotaSalida(NotaBase):
    id: int
    usuario_id: int
    fecha_creacion: datetime