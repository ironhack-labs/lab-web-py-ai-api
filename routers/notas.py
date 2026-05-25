from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status

from auth.jwt import obtener_usuario_actual
from config import notas_db, contadores
from models.nota import NotaCrear, NotaActualizar, NotaOut

router = APIRouter(prefix="/notas", tags=["Notas"])


@router.get("", response_model=list[NotaOut])
def listar_notas(
    buscar: Optional[str] = None,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    notas_usuario = [
        nota for nota in notas_db.values()
        if nota["usuario_id"] == usuario_actual["id"]
    ]

    if buscar:
        buscar_lower = buscar.lower()

        notas_usuario = [
            nota for nota in notas_usuario
            if buscar_lower in nota["titulo"].lower()
            or buscar_lower in nota["contenido"].lower()
        ]

    return notas_usuario


@router.get("/{nota_id}", response_model=NotaOut)
def obtener_nota(
    nota_id: int,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    nota = notas_db.get(nota_id)

    if nota is None or nota["usuario_id"] != usuario_actual["id"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nota no encontrada"
        )

    return nota


@router.post("", response_model=NotaOut, status_code=status.HTTP_201_CREATED)
def crear_nota(
    datos: NotaCrear,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    contadores["notas"] += 1
    nota_id = contadores["notas"]

    nueva_nota = {
        "id": nota_id,
        "usuario_id": usuario_actual["id"],
        "titulo": datos.titulo,
        "contenido": datos.contenido
    }

    notas_db[nota_id] = nueva_nota

    return nueva_nota


@router.put("/{nota_id}", response_model=NotaOut)
def editar_nota(
    nota_id: int,
    datos: NotaActualizar,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    nota = notas_db.get(nota_id)

    if nota is None or nota["usuario_id"] != usuario_actual["id"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nota no encontrada"
        )

    if datos.titulo is not None:
        nota["titulo"] = datos.titulo

    if datos.contenido is not None:
        nota["contenido"] = datos.contenido

    notas_db[nota_id] = nota

    return nota


@router.delete("/{nota_id}")
def eliminar_nota(
    nota_id: int,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    nota = notas_db.get(nota_id)

    if nota is None or nota["usuario_id"] != usuario_actual["id"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nota no encontrada"
        )

    del notas_db[nota_id]

    return {
        "mensaje": "Nota eliminada correctamente"
    }