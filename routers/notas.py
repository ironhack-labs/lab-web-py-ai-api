import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, status, Depends, Query
from models.nota import NotaCreate, NotaUpdate, NotaResponse
from auth.jwt import verificar_token
import database

router = APIRouter(prefix="/notas", tags=["Notas"])


def _nota_a_response(nota: dict) -> NotaResponse:
    return NotaResponse(**nota)


def _obtener_nota_del_usuario(nota_id: str, usuario_id: str) -> dict:
    nota = database.notas_db.get(nota_id)
    if not nota:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nota no encontrada")
    if nota["usuario_id"] != usuario_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes permiso para acceder a esta nota")
    return nota


@router.get("", response_model=list[NotaResponse])
def listar_notas(
    buscar: Optional[str] = Query(None, description="Filtrar notas por texto"),
    token: dict = Depends(verificar_token),
):
    usuario_id = token["id"]
    notas = [n for n in database.notas_db.values() if n["usuario_id"] == usuario_id]
    if buscar:
        termino = buscar.lower()
        notas = [
            n for n in notas
            if termino in n["titulo"].lower() or termino in n["contenido"].lower()
        ]
    return [_nota_a_response(n) for n in notas]


@router.get("/{nota_id}", response_model=NotaResponse)
def obtener_nota(nota_id: str, token: dict = Depends(verificar_token)):
    nota = _obtener_nota_del_usuario(nota_id, token["id"])
    return _nota_a_response(nota)


@router.post("", response_model=NotaResponse, status_code=status.HTTP_201_CREATED)
def crear_nota(nota: NotaCreate, token: dict = Depends(verificar_token)):
    ahora = datetime.utcnow()
    nueva_nota = {
        "id": str(uuid.uuid4()),
        "titulo": nota.titulo,
        "contenido": nota.contenido,
        "usuario_id": token["id"],
        "fecha_creacion": ahora,
        "fecha_actualizacion": ahora,
    }
    database.notas_db[nueva_nota["id"]] = nueva_nota
    return _nota_a_response(nueva_nota)


@router.put("/{nota_id}", response_model=NotaResponse)
def editar_nota(nota_id: str, cambios: NotaUpdate, token: dict = Depends(verificar_token)):
    nota = _obtener_nota_del_usuario(nota_id, token["id"])
    if cambios.titulo is not None:
        nota["titulo"] = cambios.titulo
    if cambios.contenido is not None:
        nota["contenido"] = cambios.contenido
    nota["fecha_actualizacion"] = datetime.utcnow()
    return _nota_a_response(nota)


@router.delete("/{nota_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_nota(nota_id: str, token: dict = Depends(verificar_token)):
    _obtener_nota_del_usuario(nota_id, token["id"])
    del database.notas_db[nota_id]
