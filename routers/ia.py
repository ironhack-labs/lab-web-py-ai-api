from fastapi import APIRouter, HTTPException, Depends, Query
from routers.auth import obtener_usuario_actual
from routers.notas import NOTAS_DB
import uuid
from datetime import datetime

router = APIRouter(prefix="/api", tags=["ia"])

CHAT_HISTORY: dict = {}


@router.post("/chat")
def chat(request: dict, usuario: dict = Depends(obtener_usuario_actual)):
    session_id = request.get("session_id", str(uuid.uuid4()))
    mensaje = request.get("mensaje", "")

    if session_id not in CHAT_HISTORY:
        CHAT_HISTORY[session_id] = []

    CHAT_HISTORY[session_id].append({"role": "user", "content": mensaje, "timestamp": datetime.utcnow().isoformat()})

    notas_usuario = [n for n in NOTAS_DB.values() if n["usuario_id"] == usuario["id"]]
    contexto = "\n".join([f"- {n['titulo']}: {n['contenido'][:100]}" for n in notas_usuario])

    respuesta = f"Basado en tus {len(notas_usuario)} notas:\n{contexto}\n\nTu mensaje: {mensaje}"

    CHAT_HISTORY[session_id].append({"role": "assistant", "content": respuesta, "timestamp": datetime.utcnow().isoformat()})

    return {"session_id": session_id, "respuesta": respuesta}


@router.get("/chat/history/{session_id}")
def historial_chat(session_id: str, usuario: dict = Depends(obtener_usuario_actual)):
    if session_id not in CHAT_HISTORY:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    return {"session_id": session_id, "historial": CHAT_HISTORY[session_id]}


@router.get("/search")
def buscar(q: str = Query(...), usuario: dict = Depends(obtener_usuario_actual)):
    notas_usuario = [n for n in NOTAS_DB.values() if n["usuario_id"] == usuario["id"]]
    resultados = [
        n for n in notas_usuario
        if q.lower() in n["titulo"].lower() or q.lower() in n["contenido"].lower()
    ]
    return {"query": q, "resultados": resultados, "total": len(resultados)}


@router.get("/context")
def contexto(usuario: dict = Depends(obtener_usuario_actual)):
    notas_usuario = [n for n in NOTAS_DB.values() if n["usuario_id"] == usuario["id"]]
    return {
        "api": "AI-Ready Notes API",
        "version": "1.0.0",
        "capacidades": [
            "CRUD de notas con autenticación JWT",
            "Búsqueda de notas por contenido",
            "Chat con contexto de notas del usuario",
            "Resumen simulado de notas",
        ],
        "usuario": usuario["email"],
        "total_notas": len(notas_usuario),
    }


@router.post("/resumir/{nota_id}")
def resumir_nota(nota_id: str, usuario: dict = Depends(obtener_usuario_actual)):
    nota = NOTAS_DB.get(nota_id)
    if not nota or nota["usuario_id"] != usuario["id"]:
        raise HTTPException(status_code=404, detail="Nota no encontrada")

    contenido = nota["contenido"]
    palabras = contenido.split()
    resumen = " ".join(palabras[:min(20, len(palabras))])
    if len(palabras) > 20:
        resumen += "..."

    return {
        "nota_id": nota_id,
        "titulo": nota["titulo"],
        "resumen": resumen,
        "longitud_original": len(contenido),
        "longitud_resumen": len(resumen),
    }
