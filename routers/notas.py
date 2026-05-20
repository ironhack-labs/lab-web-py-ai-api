from fastapi import APIRouter, HTTPException, Depends
from models.nota import NotaEntrada, NotaActualizacion, NotaSalida
from auth.jwt import verificar_token
from datetime import datetime
from typing import Optional

router = APIRouter(prefix="/notas")

# Base de datos simulada en memoria
notas = []
contador_id = 1

@router.get("")
def listar_notas(buscar: Optional[str] = None, email: str = Depends(verificar_token)):
    resultado = [n for n in notas if n["usuario_email"] == email]
    if buscar:
        resultado = [n for n in resultado if buscar.lower() in n["titulo"].lower() or buscar.lower() in n["contenido"].lower()]
    return resultado

@router.get("/{id}")
def obtener_nota(id: int, email: str = Depends(verificar_token)):
    for n in notas:
        if n["id"] == id and n["usuario_email"] == email:
            return n
    raise HTTPException(status_code=404, detail="Nota no encontrada")

@router.post("", status_code=201)
def crear_nota(nota: NotaEntrada, email: str = Depends(verificar_token)):
    global contador_id
    nueva = {
        "id": contador_id,
        "titulo": nota.titulo,
        "contenido": nota.contenido,
        "usuario_email": email,
        "creada_en": datetime.now(),
        "actualizada_en": None
    }
    notas.append(nueva)
    contador_id += 1
    return nueva

@router.put("/{id}")
def editar_nota(id: int, cambios: NotaActualizacion, email: str = Depends(verificar_token)):
    for n in notas:
        if n["id"] == id and n["usuario_email"] == email:
            if cambios.titulo is not None:
                n["titulo"] = cambios.titulo
            if cambios.contenido is not None:
                n["contenido"] = cambios.contenido
            n["actualizada_en"] = datetime.now()
            return n
    raise HTTPException(status_code=404, detail="Nota no encontrada")

@router.delete("/{id}", status_code=204)
def eliminar_nota(id: int, email: str = Depends(verificar_token)):
    for i, n in enumerate(notas):
        if n["id"] == id and n["usuario_email"] == email:
            notas.pop(i)
            return
    raise HTTPException(status_code=404, detail="Nota no encontrada")