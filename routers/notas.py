from fastapi import APIRouter, Depends, HTTPException
from auth.jwt import get_current_user
from models.nota import (
    NotaCrear,
    NotaActualizar
)

router = APIRouter(
    prefix="/notas",
    tags=["Notas"]
)

notas_db = []


@router.get("/")
def listar_notas(
    buscar: str = "",
    usuario=Depends(get_current_user)
):

    notas_usuario = []

    for nota in notas_db:

        if nota["usuario_email"] == usuario["email"]:

            if buscar.lower() in nota["contenido"].lower():
                notas_usuario.append(nota)

    return notas_usuario


@router.post("/")
def crear_nota(
    nota: NotaCrear,
    usuario=Depends(get_current_user)
):

    nueva_nota = {
        "id": len(notas_db) + 1,
        "titulo": nota.titulo,
        "contenido": nota.contenido,
        "usuario_email": usuario["email"]
    }

    notas_db.append(nueva_nota)

    return {
        "mensaje": "Nota creada",
        "nota": nueva_nota
    }


@router.get("/{nota_id}")
def obtener_nota(
    nota_id: int,
    usuario=Depends(get_current_user)
):

    for nota in notas_db:

        if (
            nota["id"] == nota_id
            and nota["usuario_email"] == usuario["email"]
        ):
            return nota

    raise HTTPException(
        status_code=404,
        detail="Nota no encontrada"
    )

@router.put("/{nota_id}")
def actualizar_nota(
    nota_id: int,
    datos: NotaActualizar,
    usuario=Depends(get_current_user)
):

    for nota in notas_db:

        if (
            nota["id"] == nota_id
            and nota["usuario_email"] == usuario["email"]
        ):

            if datos.titulo is not None:
                nota["titulo"] = datos.titulo

            if datos.contenido is not None:
                nota["contenido"] = datos.contenido

            return {
                "mensaje": "Nota actualizada",
                "nota": nota
            }

    raise HTTPException(
        status_code=404,
        detail="Nota no encontrada"
    )


@router.delete("/{nota_id}")
def eliminar_nota(
    nota_id: int,
    usuario=Depends(get_current_user)
):

    for index, nota in enumerate(notas_db):

        if (
            nota["id"] == nota_id
            and nota["usuario_email"] == usuario["email"]
        ):

            notas_db.pop(index)

            return {
                "mensaje": "Nota eliminada"
            }

    raise HTTPException(
        status_code=404,
        detail="Nota no encontrada"
    )