from fastapi import APIRouter, Depends
from auth.jwt import get_current_user
from routers.notas import notas_db

router = APIRouter(
    prefix="/api",
    tags=["IA"]
)

chat_historial = {}


@router.get("/search")
def buscar_notas(
    q: str,
    usuario=Depends(get_current_user)
):

    resultados = []

    for nota in notas_db:

        if (
            nota["usuario_email"] == usuario["email"]
            and q.lower() in nota["contenido"].lower()
        ):

            resultados.append(nota)

    return {
        "query": q,
        "resultados": resultados
    }


@router.get("/context")
def contexto_api(
    usuario=Depends(get_current_user)
):

    total_notas = 0

    for nota in notas_db:

        if nota["usuario_email"] == usuario["email"]:
            total_notas += 1

    return {
        "usuario": usuario["email"],
        "capacidades": [
            "Crear notas",
            "Buscar notas",
            "Chat contextual",
            "Resumir notas"
        ],
        "total_notas": total_notas
    }


@router.post("/chat")
def chat_ia(
    mensaje: dict,
    usuario=Depends(get_current_user)
):

    session_id = mensaje.get("session_id")
    texto = mensaje.get("mensaje")

    if session_id not in chat_historial:
        chat_historial[session_id] = []

    chat_historial[session_id].append({
        "usuario": texto
    })

    respuesta = f"Respuesta IA simulada para: {texto}"

    chat_historial[session_id].append({
        "ia": respuesta
    })

    return {
        "session_id": session_id,
        "respuesta": respuesta
    }


@router.get("/chat/history/{session_id}")
def historial_chat(
    session_id: str,
    usuario=Depends(get_current_user)
):

    historial = chat_historial.get(session_id, [])

    return {
        "session_id": session_id,
        "historial": historial
    }


@router.post("/resumir/{nota_id}")
def resumir_nota(
    nota_id: int,
    usuario=Depends(get_current_user)
):

    for nota in notas_db:

        if (
            nota["id"] == nota_id
            and nota["usuario_email"] == usuario["email"]
        ):

            resumen = nota["contenido"][:50]

            return {
                "titulo": nota["titulo"],
                "resumen": resumen + "..."
            }

    return {
        "error": "Nota no encontrada"
    }