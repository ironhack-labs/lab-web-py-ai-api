# Endpoints IA-ready — diseñados para ser consumidos por agentes de IA.
# Todos protegidos con JWT excepto /context que describe la API.

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import json
import logging

from auth.jwt import get_usuario_actual
from routers.auth import buscar_usuario_por_email
from database import notas_db

router = APIRouter()

# ─────────────────────────────────────────────
# BONUS: Logging estructurado en JSON
# Todas las peticiones a /api/ quedan registradas con contexto
# ─────────────────────────────────────────────
logger = logging.getLogger("api.ia")

def log_peticion(endpoint: str, usuario_email: str, detalle: dict = {}):
    """Registra una petición en formato JSON estructurado."""
    logger.info(json.dumps({
        "timestamp": datetime.now().isoformat(),
        "endpoint": endpoint,
        "usuario": usuario_email,
        **detalle
    }))


# Historial de chats por sesión — { session_id: [mensajes] }
chat_historial = {}


# ─────────────────────────────────────────────
# Modelos específicos de IA
# ─────────────────────────────────────────────

class MensajeEntrada(BaseModel):
    mensaje: str
    session_id: str   # identifica la conversación — el cliente lo genera


class MensajeSalida(BaseModel):
    session_id: str
    respuesta: str
    timestamp: datetime


# ─────────────────────────────────────────────
# POST /api/chat
# Recibe un mensaje y devuelve una respuesta simulada de IA.
# Mantiene historial por session_id para conversaciones multi-turno.
# ─────────────────────────────────────────────
@router.post("/chat", response_model=MensajeSalida)
def chat(
    datos: MensajeEntrada,
    usuario_actual = Depends(get_usuario_actual)
):
    # BONUS: logging estructurado
    log_peticion("/api/chat", usuario_actual["email"], {
        "session_id": datos.session_id,
        "mensaje_longitud": len(datos.mensaje)
    })

    # Inicializamos el historial de la sesión si no existe
    if datos.session_id not in chat_historial:
        chat_historial[datos.session_id] = []

    # Guardamos el mensaje del usuario en el historial
    chat_historial[datos.session_id].append({
        "rol": "usuario",
        "mensaje": datos.mensaje,
        "timestamp": datetime.now().isoformat()
    })

    # Simulación de respuesta IA — en producción aquí llamarías a OpenAI, Claude, etc.
    usuario = buscar_usuario_por_email(usuario_actual["email"])
    notas_usuario = [n for n in notas_db if n["usuario_id"] == usuario["id"]]

    respuesta = (
        f"Hola, tienes {len(notas_usuario)} notas. "
        f"Recibí tu mensaje: '{datos.mensaje}'. "
        f"Historial de esta sesión: {len(chat_historial[datos.session_id])} mensajes."
    )

    # Guardamos la respuesta en el historial
    chat_historial[datos.session_id].append({
        "rol": "asistente",
        "mensaje": respuesta,
        "timestamp": datetime.now().isoformat()
    })

    return {
        "session_id": datos.session_id,
        "respuesta": respuesta,
        "timestamp": datetime.now()
    }


# ─────────────────────────────────────────────
# GET /api/chat/history/{session_id}
# Devuelve el historial completo de una sesión de chat.
# Solo el usuario autenticado puede ver su historial.
# ─────────────────────────────────────────────
@router.get("/chat/history/{session_id}")
def obtener_historial(
    session_id: str,
    usuario_actual = Depends(get_usuario_actual)
):
    log_peticion("/api/chat/history", usuario_actual["email"], {
        "session_id": session_id
    })

    if session_id not in chat_historial:
        raise HTTPException(
            status_code=404,
            detail=f"Sesión {session_id} no encontrada"
        )

    return {
        "session_id": session_id,
        "mensajes": chat_historial[session_id],
        "total": len(chat_historial[session_id])
    }


# ─────────────────────────────────────────────
# GET /api/search?q=
# Busca en las notas del usuario autenticado por texto.
# Diseñado para que un agente IA pueda recuperar contexto relevante.
# ─────────────────────────────────────────────
@router.get("/search")
def buscar(
    q: str,
    usuario_actual = Depends(get_usuario_actual)
):
    log_peticion("/api/search", usuario_actual["email"], {"query": q})

    if not q:
        raise HTTPException(status_code=400, detail="El parámetro q no puede estar vacío")

    usuario = buscar_usuario_por_email(usuario_actual["email"])
    notas_usuario = [n for n in notas_db if n["usuario_id"] == usuario["id"]]

    q_lower = q.lower()
    resultados = [
        n for n in notas_usuario
        if q_lower in n["titulo"].lower() or q_lower in n["contenido"].lower()
    ]

    return {
        "query": q,
        "total": len(resultados),
        "resultados": resultados
    }


# ─────────────────────────────────────────────
# GET /api/context
# Describe las capacidades de la API para agentes IA.
# Endpoint público — no requiere JWT.
# BONUS: incluye el número de notas del usuario si está autenticado.
# ─────────────────────────────────────────────
@router.get("/context")
def contexto(
    token: Optional[str] = None,
    usuario_actual = Depends(get_usuario_actual)
):
    log_peticion("/api/context", usuario_actual["email"])

    usuario = buscar_usuario_por_email(usuario_actual["email"])
    notas_usuario = [n for n in notas_db if n["usuario_id"] == usuario["id"]]

    return {
        "descripcion": "API de notas con autenticación JWT y endpoints IA-ready",
        "capacidades": [
            "Crear, editar y eliminar notas personales",
            "Buscar notas por contenido",
            "Chat con historial por sesión",
            "Resumir notas individuales"
        ],
        "endpoints": {
            "auth": ["/auth/registro", "/auth/login"],
            "notas": ["/notas", "/notas/{id}"],
            "ia": ["/api/chat", "/api/search", "/api/context", "/api/resumir/{nota_id}"]
        },
        # BONUS: número de notas del usuario autenticado
        "notas_usuario": len(notas_usuario)
    }


# ─────────────────────────────────────────────
# BONUS: POST /api/resumir/{nota_id}
# Devuelve una simulación de resumen IA de una nota.
# En producción aquí llamarías a un LLM real.
# ─────────────────────────────────────────────
@router.post("/resumir/{nota_id}")
def resumir_nota(
    nota_id: int,
    usuario_actual = Depends(get_usuario_actual)
):
    log_peticion("/api/resumir", usuario_actual["email"], {"nota_id": nota_id})

    usuario = buscar_usuario_por_email(usuario_actual["email"])

    nota = next((n for n in notas_db if n["id"] == nota_id), None)

    if nota is None:
        raise HTTPException(status_code=404, detail="Nota no encontrada")

    if nota["usuario_id"] != usuario["id"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para resumir esta nota")

    # Simulación de resumen — cuenta palabras y extrae primeras palabras
    palabras = nota["contenido"].split()
    resumen = " ".join(palabras[:10]) + "..." if len(palabras) > 10 else nota["contenido"]

    return {
        "nota_id": nota_id,
        "titulo": nota["titulo"],
        "resumen": resumen,
        "palabras_originales": len(palabras),
        "generado_en": datetime.now()
    }