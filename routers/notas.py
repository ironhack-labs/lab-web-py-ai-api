# routers/notas.py
from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated, List, Optional
from datetime import datetime

from models.nota import NotaCrear, NotaSalida
from auth.jwt import verificar_token

# Nuestro router para las notas
router = APIRouter(prefix="/notas", tags=["Notas"])

# Base de datos simulada
notas_db = {}
contador_notas = 1

# --- RUTAS PROTEGIDAS ---

@router.post("/", response_model=NotaSalida)
def crear_nota(
    nota: NotaCrear, 
    # FastAPI ejecuta 'verificar_token' antes de entrar a la función
    usuario: Annotated[dict, Depends(verificar_token)]
):
    global contador_notas
    
    nueva_nota = {
        "id": contador_notas,
        "usuario_id": usuario["usuario_id"], # Asignamos la nota al usuario del token
        "titulo": nota.titulo,
        "contenido": nota.contenido,
        "fecha_creacion": datetime.now()
    }
    
    notas_db[contador_notas] = nueva_nota
    contador_notas += 1
    return nueva_nota

@router.get("/", response_model=List[NotaSalida])
def listar_notas(
    usuario: Annotated[dict, Depends(verificar_token)],
    buscar: Optional[str] = None # Parámetro opcional para que la IA pueda buscar
):
    # Filtramos solo las notas que pertenecen al usuario autenticado
    notas_usuario = [nota for nota in notas_db.values() if nota["usuario_id"] == usuario["usuario_id"]]
    
    # Si nos pasan un texto a buscar, filtramos por título o contenido
    if buscar:
        termino = buscar.lower()
        notas_usuario = [
            n for n in notas_usuario 
            if termino in n["titulo"].lower() or termino in n["contenido"].lower()
        ]
        
    return notas_usuario

@router.get("/{nota_id}", response_model=NotaSalida)
def obtener_nota(
    nota_id: int, 
    usuario: Annotated[dict, Depends(verificar_token)]
):
    nota = notas_db.get(nota_id)
    
    # Verificamos que la nota exista y sea del usuario que la pide
    if not nota or nota["usuario_id"] != usuario["usuario_id"]:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
        
    return nota

@router.delete("/{nota_id}")
def eliminar_nota(
    nota_id: int, 
    usuario: Annotated[dict, Depends(verificar_token)]
):
    nota = notas_db.get(nota_id)
    if not nota or nota["usuario_id"] != usuario["usuario_id"]:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
        
    del notas_db[nota_id]
    return {"ok": True, "mensaje": f"Nota {nota_id} eliminada"}