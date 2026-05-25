import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from models.nota import ChatMensaje
from auth.jwt import verificar_token
import database

router = APIRouter(prefix="/api", tags=["IA"])


def _buscar_notas_usuario(usuario_id: str, termino: str) -> list:
    t = termino.lower()
    return [
        n for n in database.notas_db.values()
        if n["usuario_id"] == usuario_id and (t in n["titulo"].lower() or t in n["contenido"].lower())
    ]


def _generar_respuesta_ia(mensaje: str, notas: list, historial: list) -> str:
    """Simula una respuesta de IA con contexto de las notas del usuario."""
    if not notas:
        return (
            f'Entendido, recibí tu mensaje: "{mensaje}". '
            "No encontré notas relevantes en tu historial. "
            "Puedes crear notas con POST /notas para que pueda ayudarte mejor."
        )
    resumen = "; ".join(f'"{n["titulo"]}"' for n in notas[:3])
    return (
        f'Basándome en tus notas ({resumen}), '
        f'puedo decirte que tu mensaje "{mensaje}" tiene relación con ese contenido. '
        f"Tienes {len(notas)} nota(s) que podrían ser relevantes."
    )


@router.post("/chat")
def chat(payload: ChatMensaje, token: dict = Depends(verificar_token)):
    usuario_id = token["id"]
    session_id = payload.session_id or str(uuid.uuid4())

    if session_id not in database.chat_sessions:
        database.chat_sessions[session_id] = {
            "session_id": session_id,
            "usuario_id": usuario_id,
            "mensajes": [],
        }

    sesion = database.chat_sessions[session_id]
    if sesion["usuario_id"] != usuario_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sesión no pertenece al usuario")

    notas_relevantes = _buscar_notas_usuario(usuario_id, payload.mensaje)
    respuesta = _generar_respuesta_ia(payload.mensaje, notas_relevantes, sesion["mensajes"])

    ahora = datetime.utcnow().isoformat()
    sesion["mensajes"].append({"role": "user", "content": payload.mensaje, "timestamp": ahora})
    sesion["mensajes"].append({"role": "assistant", "content": respuesta, "timestamp": ahora})

    return {
        "session_id": session_id,
        "respuesta": respuesta,
        "timestamp": ahora,
        "notas_contexto": len(notas_relevantes),
    }


@router.get("/chat/history/{session_id}")
def historial_chat(session_id: str, token: dict = Depends(verificar_token)):
    sesion = database.chat_sessions.get(session_id)
    if not sesion:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sesión no encontrada")
    if sesion["usuario_id"] != token["id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes acceso a esta sesión")
    return {"session_id": session_id, "mensajes": sesion["mensajes"]}


@router.get("/search")
def buscar(q: str = Query(..., description="Término de búsqueda"), token: dict = Depends(verificar_token)):
    resultados = _buscar_notas_usuario(token["id"], q)
    return {
        "query": q,
        "total": len(resultados),
        "resultados": [
            {"id": n["id"], "titulo": n["titulo"], "extracto": n["contenido"][:150]}
            for n in resultados
        ],
    }


@router.get("/context")
def contexto(token: dict = Depends(verificar_token)):
    usuario_id = token["id"]
    total_notas = sum(1 for n in database.notas_db.values() if n["usuario_id"] == usuario_id)
    return {
        "api": "API IA-ready con autenticación",
        "version": "1.0.0",
        "usuario": token.get("nombre"),
        "total_notas": total_notas,
        "capacidades": [
            "Gestión de notas personales (CRUD completo)",
            "Búsqueda de notas por texto con GET /api/search?q=",
            "Chat con contexto de notas via POST /api/chat",
            "Historial de sesión de chat via GET /api/chat/history/{session_id}",
            "Resumen simulado de nota via POST /api/resumir/{nota_id}",
        ],
        "autenticacion": "JWT Bearer Token — obtener token en POST /auth/login",
        "endpoints_disponibles": {
            "POST /auth/registro": "Registrar nuevo usuario",
            "POST /auth/login": "Iniciar sesión y obtener JWT",
            "GET /notas": "Listar notas (con ?buscar= para filtrar)",
            "POST /notas": "Crear nota",
            "GET /notas/{id}": "Obtener nota por ID",
            "PUT /notas/{id}": "Editar nota",
            "DELETE /notas/{id}": "Eliminar nota",
            "POST /api/chat": "Chat con IA usando contexto de tus notas",
            "GET /api/chat/history/{session_id}": "Ver historial de sesión",
            "GET /api/search?q=": "Buscar en notas",
            "GET /api/context": "Descripción de capacidades (este endpoint)",
            "POST /api/resumir/{nota_id}": "Resumen simulado de una nota",
        },
    }


@router.post("/resumir/{nota_id}")
def resumir_nota(nota_id: str, token: dict = Depends(verificar_token)):
    nota = database.notas_db.get(nota_id)
    if not nota:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nota no encontrada")
    if nota["usuario_id"] != token["id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes permiso para resumir esta nota")

    contenido = nota["contenido"]
    palabras = contenido.split()
    # Simulación de resumen: primeras 20 palabras + indicador de longitud
    extracto = " ".join(palabras[:20]) + ("..." if len(palabras) > 20 else "")
    resumen = f"[Resumen IA simulado] {extracto}"

    return {
        "nota_id": nota_id,
        "titulo": nota["titulo"],
        "resumen": resumen,
        "palabras_originales": len(palabras),
        "reduccion_porcentaje": round((1 - min(20, len(palabras)) / max(len(palabras), 1)) * 100, 1),
        "generado_en": datetime.utcnow().isoformat(),
    }
