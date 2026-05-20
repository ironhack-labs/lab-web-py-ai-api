from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional, List, Dict
from auth.jwt import obtener_usuario_actual
from routers.notas import notas_db  # Importamos la base de datos simulada de notas

router = APIRouter(prefix="/api", tags=["Inteligencia Artificial"])

# Almacenamiento simulado para historiales de chat: {session_id: [{"role": str, "content": str}]}
historial_chats: Dict[str, List[Dict[str, str]]] = {}

@router.get("/context")
def obtener_contexto(usuario_actual: str = Depends(obtener_usuario_actual)):
    # Bonus: Contar notas del usuario autenticado
    total_notas = len([n for n in notas_db if n["usuario_id"] == usuario_actual])
    
    return {
        "descripcion": "API de gestión de notas optimizada para agentes de IA.",
        "capacidades": [
            "Búsqueda semántica y por texto en notas",
            "Gestión de contexto y chat por sesión",
            "Resúmenes automáticos de contenido"
        ],
        "total_notas_usuario": total_notas
    }

@router.get("/search")
def buscar_en_notas(q: str, usuario_actual: str = Depends(obtener_usuario_actual)):
    # Buscar texto en las notas que pertenezcan al usuario
    query = q.lower()
    resultados = [
        {
            "id": n["id"],
            "titulo": n["titulo"],
            "contenido": n["contenido"]
        }
        for n in notas_db 
        if n["usuario_id"] == usuario_actual and (query in n["titulo"].lower() or query in n["contenido"].lower())
    ]
    return {"query": q, "resultados": resultados}

@router.post("/chat")
def interactuar_chat(session_id: str, mensaje: str, usuario_actual: str = Depends(obtener_usuario_actual)):
    # Inicializar la sesión de chat si no existe
    if session_id not in historial_chats:
        historial_chats[session_id] = []
        
    # Registrar mensaje del usuario
    historial_chats[session_id].append({"role": "user", "content": mensaje})
    
    # Obtener notas del usuario para simular el contexto que leería la IA
    notas_usuario = [n["contenido"] for n in notas_db if n["usuario_id"] == usuario_actual]
    contexto_notas = " | ".join(notas_usuario) if notas_usuario else "No hay notas disponibles."
    
    # Simulación de respuesta del agente de IA usando el contexto
    respuesta_ia = f"Simulación de IA: He procesado tu mensaje '{mensaje}'. Mi contexto actual contiene: {contexto_notas[:100]}..."
    
    # Registrar respuesta de la IA
    historial_chats[session_id].append({"role": "assistant", "content": respuesta_ia})
    
    return {"session_id": session_id, "respuesta": respuesta_ia}

@router.get("/chat/history/{session_id}")
def obtener_historial_chat(session_id: str, usuario_actual: str = Depends(obtener_usuario_actual)):
    if session_id not in historial_chats:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sesión de chat no encontrada")
    return {"session_id": session_id, "historial": historial_chats[session_id]}

# Bonus: Endpoint para simular el resumen IA de una nota específica
@router.post("/resumir/{nota_id}")
def resumir_nota(nota_id: int, usuario_actual: str = Depends(obtener_usuario_actual)):
    # Buscar nota y verificar propiedad
    nota_encontrada = None
    for n in notas_db:
        if n["id"] == nota_id:
            if n["usuario_id"] != usuario_actual:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes acceso a esta nota")
            nota_encontrada = n
            break
            
    if not nota_encontrada:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nota no encontrada")
        
    # Simular procesamiento de resumen
    resumen_simulado = f"Resumen IA de '{nota_encontrada['titulo']}': Este es un extracto simulado del contenido de la nota que tiene un total de {len(nota_encontrada['contenido'])} caracteres."
    
    return {
        "nota_id": nota_id,
        "resumen": resumen_simulado
    }