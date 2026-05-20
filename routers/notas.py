from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from datetime import datetime
from models.nota import NotaCreacion, NotaSalida
from auth.jwt import obtener_usuario_actual

router = APIRouter(prefix="/notas", tags=["Notas"])

# Base de datos simulada para notas
notas_db = []
id_nota_contador = 1

@router.get("/", response_model=List[NotaSalida])
def listar_notas(
    buscar: Optional[str] = None, 
    usuario_actual: str = Depends(obtener_usuario_actual)
):
    # Filtrar notas que pertenecen al usuario autenticado
    notas_usuario = [n for n in notas_db if n["usuario_id"] == usuario_actual]
    
    # Aplicar filtro opcional por texto en título o contenido
    if buscar:
        buscar = buscar.lower()
        notas_usuario = [
            n for n in notas_usuario 
            if buscar in n["titulo"].lower() or buscar in n["contenido"].lower()
        ]
        
    return notas_usuario

@router.get("/{id}", response_model=NotaSalida)
def obtener_nota(id: int, usuario_actual: str = Depends(obtener_usuario_actual)):
    # Buscar la nota por ID y comprobar propiedad
    for nota in notas_db:
        if nota["id"] == id:
            if nota["usuario_id"] != usuario_actual:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="No tienes permiso para acceder a esta nota"
                )
            return nota
            
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nota no encontrada")

@router.post("/", response_model=NotaSalida, status_code=status.HTTP_201_CREATED)
def crear_nota(nota: NotaCreacion, usuario_actual: str = Depends(obtener_usuario_actual)):
    global id_nota_contador
    
    nueva_nota = {
        "id": id_nota_contador,
        "usuario_id": usuario_actual,  # El dueño de la nota es el email del JWT
        "titulo": nota.titulo,
        "contenido": nota.contenido,
        "creada_en": datetime.utcnow()
    }
    
    notas_db.append(nueva_nota)
    id_nota_contador += 1
    return nueva_nota

@router.put("/{id}", response_model=NotaSalida)
def editar_nota(id: int, nota_actualizada: NotaCreacion, usuario_actual: str = Depends(obtener_usuario_actual)):
    for nota in notas_db:
        if nota["id"] == id:
            if nota["usuario_id"] != usuario_actual:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="No tienes permiso para editar esta nota"
                )
            
            nota["titulo"] = nota_actualizada.titulo
            nota["contenido"] = nota_actualizada.contenido
            return nota
            
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nota no encontrada")

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_nota(id: int, usuario_actual: str = Depends(obtener_usuario_actual)):
    global notas_db
    for nota in notas_db:
        if nota["id"] == id:
            if nota["usuario_id"] != usuario_actual:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="No tienes permiso para eliminar esta nota"
                )
            
            notas_db.remove(nota)
            return
            
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nota no encontrada")