from fastapi import APIRouter, HTTPException, Depends, Query
from routers.auth import obtener_usuario_actual
from models.nota import NotaCreate, NotaUpdate, NotaRespuesta
from datetime import datetime
import uuid

router = APIRouter(prefix="/notas", tags=["notas"])

NOTAS_DB: dict = {}


@router.get("/")
def listar_notas(buscar: str = Query(None), usuario: dict = Depends(obtener_usuario_actual)):
    notas = [n for n in NOTAS_DB.values() if n["usuario_id"] == usuario["id"]]
    if buscar:
        notas = [n for n in notas if buscar.lower() in n["titulo"].lower() or buscar.lower() in n["contenido"].lower()]
    return notas


@router.get("/{nota_id}")
def obtener_nota(nota_id: str, usuario: dict = Depends(obtener_usuario_actual)):
    nota = NOTAS_DB.get(nota_id)
    if not nota or nota["usuario_id"] != usuario["id"]:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
    return nota


@router.post("/")
def crear_nota(nota_data: NotaCreate, usuario: dict = Depends(obtener_usuario_actual)):
    nota_id = str(uuid.uuid4())
    ahora = datetime.utcnow().isoformat()
    nota = {
        "id": nota_id,
        "titulo": nota_data.titulo,
        "contenido": nota_data.contenido,
        "usuario_id": usuario["id"],
        "creado_en": ahora,
        "actualizado_en": ahora,
    }
    NOTAS_DB[nota_id] = nota
    return nota


@router.put("/{nota_id}")
def editar_nota(nota_id: str, nota_data: NotaUpdate, usuario: dict = Depends(obtener_usuario_actual)):
    nota = NOTAS_DB.get(nota_id)
    if not nota or nota["usuario_id"] != usuario["id"]:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
    if nota_data.titulo is not None:
        nota["titulo"] = nota_data.titulo
    if nota_data.contenido is not None:
        nota["contenido"] = nota_data.contenido
    nota["actualizado_en"] = datetime.utcnow().isoformat()
    NOTAS_DB[nota_id] = nota
    return nota


@router.delete("/{nota_id}")
def eliminar_nota(nota_id: str, usuario: dict = Depends(obtener_usuario_actual)):
    nota = NOTAS_DB.get(nota_id)
    if not nota or nota["usuario_id"] != usuario["id"]:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
    del NOTAS_DB[nota_id]
    return {"mensaje": "Nota eliminada"}
