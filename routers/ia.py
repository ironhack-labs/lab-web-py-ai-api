# routers/ia.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Annotated, Optional, List
import uuid
from datetime import datetime

from auth.jwt import verificar_token
from routers.notas import notas_db # Importamos las notas para poder buscar en ellas

router = APIRouter(prefix="/api", tags=["Inteligencia Artificial"])

# --- MODELOS DE DATOS PARA LA IA ---
class MensajeEntrada(BaseModel):
    contenido: str
    session_id: Optional[str] = None

class MensajeSalida(BaseModel):
    session_id: str
    respuesta: str
    timestamp: str

class ResultadoBusqueda(BaseModel):
    id: int
    titulo: str
    score_relevancia: float
    extracto: str

# Base de datos en memoria para el historial de los agentes
historial_db = {}

# --- 1. ENDPOINT DE CONTEXTO (El manual de instrucciones) ---
@router.get("/context")
def obtener_contexto():
    """Describe a la IA qué puede hacer en esta API."""
    return {
        "nombre": "API Sistema de Notas IA",
        "version": "1.0.0",
        "capacidades": ["crear_notas", "buscar_notas", "leer_historial"],
        "endpoints": [
            {"ruta": "/api/chat", "metodo": "POST", "uso": "Conversar con el usuario"},
            {"ruta": "/api/search", "metodo": "GET", "uso": "Buscar en la base de conocimiento"}
        ]
    }

# --- 2. ENDPOINT DE BÚSQUEDA (Para RAG - Retrieval-Augmented Generation) ---
@router.get("/search", response_model=List[ResultadoBusqueda])
def buscar_notas(
    q: str, 
    usuario: Annotated[dict, Depends(verificar_token)] # Protegido con JWT
):
    """Busca un término específico SOLO en las notas del usuario autenticado."""
    termino = q.lower()
    resultados = []
    
    for nota in notas_db.values():
        if nota["usuario_id"] == usuario["usuario_id"]:
            # Búsqueda muy básica (en el mundo real usarías vectores/embeddings)
            if termino in nota["titulo"].lower() or termino in nota["contenido"].lower():
                resultados.append({
                    "id": nota["id"],
                    "titulo": nota["titulo"],
                    "score_relevancia": 0.85, # Simulado
                    "extracto": nota["contenido"][:50] + "..." # Devolvemos un trozo
                })
                
    return resultados

# --- 3. ENDPOINT DE CHAT (Conversación) ---
@router.post("/chat", response_model=MensajeSalida)
def chat_ia(
    mensaje: MensajeEntrada,
    usuario: Annotated[dict, Depends(verificar_token)] # Protegido con JWT
):
    # Si la IA no manda un session_id, generamos uno nuevo
    session_id = mensaje.session_id or str(uuid.uuid4())
    
    if session_id not in historial_db:
        historial_db[session_id] = []
        
    # Guardamos el mensaje del usuario
    historial_db[session_id].append({"rol": "usuario", "contenido": mensaje.contenido})
    
    # Aquí es donde harías la llamada real a la API de IA a usar
    respuesta_simulada = f"Soy tu asistente. He recibido tu mensaje: '{mensaje.contenido}'. ¿En qué más te ayudo, usuario {usuario['usuario_id']}?"
    
    # Guardamos la respuesta de la IA
    historial_db[session_id].append({"rol": "asistente", "contenido": respuesta_simulada})
    
    return {
        "session_id": session_id,
        "respuesta": respuesta_simulada,
        "timestamp": datetime.now().isoformat()
    }

# --- 4. ENDPOINT DE HISTORIAL (Memoria) ---
@router.get("/chat/history/{session_id}")
def obtener_historial(
    session_id: str,
    usuario: Annotated[dict, Depends(verificar_token)]
):
    """Devuelve la conversación pasada para que la IA tenga contexto."""
    if session_id not in historial_db:
        # Error hiper-descriptivo para la IA
        raise HTTPException(status_code=404, detail={
            "error": "Sesión no encontrada",
            "codigo": "SESSION_NOT_FOUND",
            "accion_sugerida": "Inicia un chat en /api/chat sin enviar session_id"
        })
        
    return {"ok": True, "mensajes": historial_db[session_id]}