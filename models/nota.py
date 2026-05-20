# Modelos Pydantic para el dominio de notas.
# Mismo patrón que usuario: entrada, salida y modelo interno.

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

# Lo que recibe la API al crear una nota
class NotaEntrada(BaseModel):
    titulo: str = Field(min_length=1, max_length=100)
    contenido: str = Field(min_length=1)

# Lo que recibe la API al editar — PUT requiere todos los campos
# a diferencia del PATCH del lab anterior
class NotaActualizacion(BaseModel):
    titulo: str = Field(min_length=1, max_length=100)
    contenido: str = Field(min_length=1)

# Lo que devuelve la API — incluye metadatos generados por el servidor
class NotaSalida(BaseModel):
    id: int
    titulo: str
    contenido: str
    creada_en: datetime
    actualizada_en: Optional[datetime]
    usuario_id: int        # sabemos a qué usuario pertenece