from typing import Optional
from pydantic import BaseModel


class NotaCrear(BaseModel):
    titulo: str
    contenido: str


class NotaActualizar(BaseModel):
    titulo: Optional[str] = None
    contenido: Optional[str] = None


class NotaOut(BaseModel):
    id: int
    usuario_id: int
    titulo: str
    contenido: str