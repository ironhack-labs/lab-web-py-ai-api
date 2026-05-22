from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from models.nota import Nota, NotaCreate
from models.usuario import UsuarioInDB
from auth.jwt import obtener_usuario_actual
import main

router = APIRouter()

@router.get("", response_model=List[Nota])
def listar_notas(
    buscar: Optional[str] = None, 
    current_user: UsuarioInDB = Depends(obtener_usuario_actual)
):
    notas_usuario = [
        Nota(**n) for n in main.notas_db.values() 
        if n["usuario_id"] == current_user.id
    ]
    
    if buscar:
        termino = buscar.lower()
        notas_usuario = [
            n for n in notas_usuario 
            if termino in n.titulo.lower() or termino in n.contenido.lower()
        ]
        
    return notas_usuario

@router.get("/{id}", response_model=Nota)
def obtener_nota(
    id: int, 
    current_user: UsuarioInDB = Depends(obtener_usuario_actual)
):
    nota_dict = main.notas_db.get(id)
    
    if not nota_dict or nota_dict["usuario_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Nota no encontrada"
        )
        
    return Nota(**nota_dict)

@router.post("", response_model=Nota, status_code=status.HTTP_201_CREATED)
def crear_nota(
    nota_in: NotaCreate, 
    current_user: UsuarioInDB = Depends(obtener_usuario_actual)
):
    nuevo_id = len(main.notas_db) + 1
    
    nota_dict = {
        "id": nuevo_id,
        "titulo": nota_in.titulo,
        "contenido": nota_in.contenido,
        "usuario_id": current_user.id
    }
    
    main.notas_db[nuevo_id] = nota_dict
    return Nota(**nota_dict)

@router.put("/{id}", response_model=Nota)
def editar_nota(
    id: int, 
    nota_in: NotaCreate, 
    current_user: UsuarioInDB = Depends(obtener_usuario_actual)
):
    nota_dict = main.notas_db.get(id)
    
    if not nota_dict or nota_dict["usuario_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Nota no encontrada"
        )

    nota_dict["titulo"] = nota_in.titulo
    nota_dict["contenido"] = nota_in.contenido
    
    main.notas_db[id] = nota_dict
    return Nota(**nota_dict)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_nota(
    id: int, 
    current_user: UsuarioInDB = Depends(obtener_usuario_actual)
):
    nota_dict = main.notas_db.get(id)
    
    if not nota_dict or nota_dict["usuario_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Nota no encontrada"
        )
        
    del main.notas_db[id]
    return None



api_bonus_router = APIRouter(tags=["Bonus IA-Ready"])

@api_bonus_router.get("/api/context") # <-- Ponemos la ruta explícita aquí
def obtener_contexto_ia(current_user: UsuarioInDB = Depends(obtener_usuario_actual)):
    total_notas = sum(1 for n in main.notas_db.values() if n["usuario_id"] == current_user.id)
    return {
        "usuario_id": current_user.id,
        "email": current_user.email,
        "total_notas": total_notas,
        "role_context": "Este usuario está usando un asistente de IA integrado."
    }

@api_bonus_router.post("/api/resumir/{nota_id}") # <-- Ponemos la ruta explícita aquí
def resumir_nota_ia(nota_id: int, current_user: UsuarioInDB = Depends(obtener_usuario_actual)):
    nota_dict = main.notas_db.get(nota_id)
    if not nota_dict or nota_dict["usuario_id"] != current_user.id:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
        
    return {
        "nota_id": nota_id,
        "titulo_nota": nota_dict["titulo"],
        "resumen": f"🤖 [Simulación IA]: Resumen de '{nota_dict['titulo']}'..."
    }