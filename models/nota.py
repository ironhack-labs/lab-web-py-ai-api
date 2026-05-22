from pydantic import BaseModel

class NotaBase(BaseModel):
    titulo: str
    contenido: str

class NotaCreate(NotaBase):
    pass

class Nota(NotaBase):
    id: int
    usuario_id: int