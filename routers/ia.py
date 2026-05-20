from fastapi import APIRouter, Depends, HTTPException
from auth.jwt import verificar_token
from routers.notas import notas
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/api")

# Historial de chats en memoria
historial_chats = {}

@router.get("/context")
def contexto(email: str = Depends(verificar_token)):
    notas_usuario = [n for n in notas if n["usuario_email"] == email]
    return {
        "descripcion": "API de notas lista para ser consumida por un agente de IA",
        "capacidades": [
            "Consultar historial de notas del usuario",
            "Buscar notas por contenido",
            "Chat con contexto de las notas del usuario"
        ],
        "total_notas": len(notas_usuario)
    }

@router.get("/search")
def buscar(q: str, email: str = Depends(verificar_token)):
    resultados = [
        n for n in notas
        if n["usuario_email"] == email and (
            q.lower() in n["titulo"].lower() or
            q.lower() in n["contenido"].lower()
        )
    ]
    return {"query": q, "resultados": resultados, "total": len(resultados)}

@router.post("/chat")
def chat(mensaje: dict, email: str = Depends(verificar_token)):
    session_id = mensaje.get("session_id", "default")
    texto = mensaje.get("mensaje", "")
    notas_usuario = [n for n in notas if n["usuario_email"] == email]

    if session_id not in historial_chats:
        historial_chats[session_id] = []

    historial_chats[session_id].append({
        "rol": "usuario",
        "mensaje": texto,
        "timestamp": datetime.now().isoformat()
    })

    contexto_notas = "\n".join([f"- {n['titulo']}: {n['contenido']}" for n in notas_usuario])
    respuesta = f"Tienes {len(notas_usuario)} notas. {('Tus notas son: ' + contexto_notas) if notas_usuario else 'No tienes notas aún.'}"

    historial_chats[session_id].append({
        "rol": "asistente",
        "mensaje": respuesta,
        "timestamp": datetime.now().isoformat()
    })

    return {"session_id": session_id, "respuesta": respuesta}

@router.get("/chat/history/{session_id}")
def historial(session_id: str, email: str = Depends(verificar_token)):
    return {"session_id": session_id, "historial": historial_chats.get(session_id, [])}

@router.post("/resumir/{nota_id}")
def resumir(nota_id: int, email: str = Depends(verificar_token)):
    for n in notas:
        if n["id"] == nota_id and n["usuario_email"] == email:
            resumen = n["contenido"][:100] + "..." if len(n["contenido"]) > 100 else n["contenido"]
            return {"nota_id": nota_id, "resumen": resumen}
    raise HTTPException(status_code=404, detail="Nota no encontrada")