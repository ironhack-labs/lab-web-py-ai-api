from pydantic import BaseModel
from datetime import datetime

class NotaBase(BaseModel):
    titulo: str
    contenido: str

class NotaCreacion(NotaBase):
    pass

class NotaSalida(NotaBase):
    id: int
    usuario_id: int
    creada_en: datetime

    class Config:
        from_attributes = True