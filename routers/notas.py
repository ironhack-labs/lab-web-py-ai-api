# CRUD de notas — todos los endpoints están protegidos con JWT.
# Cada usuario solo puede ver y modificar sus propias notas.

from fastapi import APIRouter, HTTPException, Depends, status
from datetime import datetime
from typing import Optional

from models.nota import NotaEntrada, NotaActualizacion, NotaSalida
from auth.jwt import get_usuario_actual
from routers.auth import buscar_usuario_por_email

import database
from database import notas_db

router = APIRouter()




# ─────────────────────────────────────────────
# Función auxiliar
# Busca una nota por id — lanza 404 si no existe
# ─────────────────────────────────────────────
def buscar_nota_o_404(nota_id: int):
    nota = next((n for n in notas_db if n["id"] == nota_id), None)
    if nota is None:
        raise HTTPException(status_code=404, detail=f"Nota con id {nota_id} no encontrada")
    return nota


# ─────────────────────────────────────────────
# GET /notas
# Lista todas las notas del usuario autenticado.
# Acepta ?buscar= para filtrar por texto en título o contenido.
# ─────────────────────────────────────────────
@router.get("/", response_model=list[NotaSalida])
def listar_notas(
    buscar: Optional[str] = None,
    usuario_actual = Depends(get_usuario_actual)  # JWT — extrae el usuario del token
):
    usuario = buscar_usuario_por_email(usuario_actual["email"])

    # Filtramos solo las notas del usuario autenticado
    resultado = [n for n in notas_db if n["usuario_id"] == usuario["id"]]

    # Búsqueda por texto en título o contenido — case insensitive
    if buscar:
        buscar_lower = buscar.lower()
        resultado = [
            n for n in resultado
            if buscar_lower in n["titulo"].lower() or buscar_lower in n["contenido"].lower()
        ]

    return resultado


# ─────────────────────────────────────────────
# GET /notas/{id}
# Devuelve una nota — solo si pertenece al usuario autenticado.
# ─────────────────────────────────────────────
@router.get("/{nota_id}", response_model=NotaSalida)
def obtener_nota(
    nota_id: int,
    usuario_actual = Depends(get_usuario_actual)
):
    nota = buscar_nota_o_404(nota_id)
    usuario = buscar_usuario_por_email(usuario_actual["email"])

    # Verificamos que la nota pertenece al usuario autenticado
    # 403 Forbidden — la nota existe pero no es tuya
    if nota["usuario_id"] != usuario["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver esta nota"
        )

    return nota


# ─────────────────────────────────────────────
# POST /notas
# Crea una nueva nota asociada al usuario autenticado.
# ─────────────────────────────────────────────
@router.post("/", response_model=NotaSalida, status_code=201)
def crear_nota(
    datos: NotaEntrada,
    usuario_actual = Depends(get_usuario_actual)
):

    usuario = buscar_usuario_por_email(usuario_actual["email"])

    nueva_nota = {
        "id": database.notas_contador,
        "titulo": datos.titulo,
        "contenido": datos.contenido,
        "creada_en": datetime.now(),
        "actualizada_en": None,
        "usuario_id": usuario["id"]   # vinculamos la nota al usuario autenticado
    }

    notas_db.append(nueva_nota)
    database.notas_contador += 1

    return nueva_nota


# ─────────────────────────────────────────────
# PUT /notas/{id}
# Reemplaza todos los campos de una nota.
# PUT es completo — diferente al PATCH del lab anterior.
# ─────────────────────────────────────────────
@router.put("/{nota_id}", response_model=NotaSalida)
def actualizar_nota(
    nota_id: int,
    datos: NotaActualizacion,
    usuario_actual = Depends(get_usuario_actual)
):
    nota = buscar_nota_o_404(nota_id)
    usuario = buscar_usuario_por_email(usuario_actual["email"])

    if nota["usuario_id"] != usuario["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para editar esta nota"
        )

    # PUT reemplaza todos los campos — actualizamos el timestamp
    nota["titulo"] = datos.titulo
    nota["contenido"] = datos.contenido
    nota["actualizada_en"] = datetime.now()

    return nota


# ─────────────────────────────────────────────
# DELETE /notas/{id}
# Elimina una nota — solo si pertenece al usuario autenticado.
# ─────────────────────────────────────────────
@router.delete("/{nota_id}", status_code=204)
def eliminar_nota(
    nota_id: int,
    usuario_actual = Depends(get_usuario_actual)
):
    nota = buscar_nota_o_404(nota_id)
    usuario = buscar_usuario_por_email(usuario_actual["email"])

    if nota["usuario_id"] != usuario["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para eliminar esta nota"
        )

    indice = next(i for i, n in enumerate(notas_db) if n["id"] == nota_id)
    notas_db.pop(indice)