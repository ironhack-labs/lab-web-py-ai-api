from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from auth.jwt import obtener_usuario_actual
from config import notas_db, historial_chat_db

router = APIRouter(prefix="/api", tags=["IA"])


class ChatRequest(BaseModel):
    session_id: str
    mensaje: str


class ChatResponse(BaseModel):
    session_id: str
    respuesta: str
    contexto_usado: list[str]


def obtener_notas_usuario(usuario_id: int):
    return [
        nota for nota in notas_db.values()
        if nota["usuario_id"] == usuario_id
    ]


@router.post("/chat", response_model=ChatResponse)
def chat_con_contexto(
    datos: ChatRequest,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    notas_usuario = obtener_notas_usuario(usuario_actual["id"])

    mensaje_lower = datos.mensaje.lower()

    notas_relevantes = [
        nota for nota in notas_usuario
        if mensaje_lower in nota["titulo"].lower()
        or mensaje_lower in nota["contenido"].lower()
    ]

    if not notas_relevantes:
        notas_relevantes = notas_usuario[:3]

    contexto = [
        f"{nota['titulo']}: {nota['contenido']}"
        for nota in notas_relevantes
    ]

    if contexto:
        respuesta = (
            "Respuesta simulada de IA: he revisado tus notas y he encontrado "
            "información relacionada con tu consulta. "
            f"Contexto usado: {' | '.join(contexto)}"
        )
    else:
        respuesta = (
            "Respuesta simulada de IA: todavía no tienes notas guardadas, "
            "así que no puedo usar contexto personal."
        )

    historial_chat_db.setdefault(datos.session_id, [])

    historial_chat_db[datos.session_id].append({
        "usuario_id": usuario_actual["id"],
        "mensaje": datos.mensaje,
        "respuesta": respuesta
    })

    return {
        "session_id": datos.session_id,
        "respuesta": respuesta,
        "contexto_usado": contexto
    }


@router.get("/chat/history/{session_id}")
def obtener_historial(
    session_id: str,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    historial = historial_chat_db.get(session_id, [])

    historial_usuario = [
        item for item in historial
        if item["usuario_id"] == usuario_actual["id"]
    ]

    return {
        "session_id": session_id,
        "historial": historial_usuario
    }


@router.get("/search")
def buscar_notas_ia(
    q: str = Query(..., min_length=1),
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    q_lower = q.lower()

    resultados = [
        nota for nota in obtener_notas_usuario(usuario_actual["id"])
        if q_lower in nota["titulo"].lower()
        or q_lower in nota["contenido"].lower()
    ]

    return {
        "query": q,
        "total": len(resultados),
        "resultados": resultados
    }


@router.get("/context")
def obtener_contexto_api(
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    notas_usuario = obtener_notas_usuario(usuario_actual["id"])

    return {
        "nombre": "API IA-ready de notas",
        "descripcion": "API con autenticación JWT, CRUD de notas y endpoints preparados para un agente de IA.",
        "usuario": usuario_actual["email"],
        "numero_notas": len(notas_usuario),
        "capacidades": [
            "Crear notas",
            "Listar notas",
            "Buscar notas por texto",
            "Consultar historial de chat por sesión",
            "Simular respuestas IA usando notas como contexto",
            "Resumir notas de forma simulada"
        ],
        "endpoints": {
            "auth": [
                "POST /auth/registro",
                "POST /auth/login"
            ],
            "notas": [
                "GET /notas",
                "GET /notas/{id}",
                "POST /notas",
                "PUT /notas/{id}",
                "DELETE /notas/{id}"
            ],
            "ia": [
                "POST /api/chat",
                "GET /api/chat/history/{session_id}",
                "GET /api/search?q=",
                "GET /api/context",
                "POST /api/resumir/{nota_id}"
            ]
        }
    }


@router.post("/resumir/{nota_id}")
def resumir_nota(
    nota_id: int,
    usuario_actual: dict = Depends(obtener_usuario_actual)
):
    nota = notas_db.get(nota_id)

    if nota is None or nota["usuario_id"] != usuario_actual["id"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nota no encontrada"
        )

    contenido = nota["contenido"]

    resumen = contenido[:120]

    if len(contenido) > 120:
        resumen += "..."

    return {
        "nota_id": nota_id,
        "titulo": nota["titulo"],
        "resumen_simulado": resumen
    }