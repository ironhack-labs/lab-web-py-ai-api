import json
import logging
import sys
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from typing import List, Dict, Any
from auth.jwt import obtener_usuario_actual
from models.usuario import UsuarioInDB
import main


logger = logging.getLogger("api_ia_logger")
logger.setLevel(logging.INFO)


if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter('%(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

def registrar_log_json(ruta: str, metodo: str, usuario_id: int, detalles: Dict[str, Any]):
    """Helper para emitir logs estructurados en formato JSON legible por agentes de monitoreo"""
    log_data = {
        "contexto": "api_ia",
        "ruta": ruta,
        "metodo": metodo,
        "usuario_id": usuario_id,
        "detalles": detalles
    }
    logger.info(json.dumps(log_data, ensure_ascii=False))


router = APIRouter()


class ChatMessageInput(BaseModel):
    session_id: str
    mensaje: str

class ChatResponse(BaseModel):
    session_id: str
    respuesta: str


@router.post("/chat", response_model=ChatResponse)
def chat_ia(payload: ChatMessageInput, current_user: UsuarioInDB = Depends(obtener_usuario_actual)):

    if payload.session_id not in main.chats_db:
        main.chats_db[payload.session_id] = []
    
    historial = main.chats_db[payload.session_id]
    

    historial.append({"role": "user", "content": payload.mensaje})
    

    notas_usuario = [
        f"- {n['titulo']}: {n['contenido']}" 
        for n in main.notas_db.values() if n["usuario_id"] == current_user.id
    ]
    contexto_notas = "\n".join(notas_usuario) if notas_usuario else "El usuario no tiene notas guardadas."
    

    if "notas" in payload.mensaje.lower() or "qué tengo" in payload.mensaje.lower():
        respuesta_ia = f"Analizando tus notas... Actualmente tienes {len(notas_usuario)} notas. Aquí un resumen del contexto que manejo:\n{contexto_notas}"
    else:
        respuesta_ia = f"Hola. He recibido tu mensaje: '{payload.mensaje}'. Tengo acceso a tus notas de texto en caso de que necesites que analice o busque algo dentro de ellas."
        

    historial.append({"role": "assistant", "content": respuesta_ia})
    
   
    registrar_log_json("/api/chat", "POST", current_user.id, {"session_id": payload.session_id, "longitud_historial": len(historial)})
    
    return ChatResponse(session_id=payload.session_id, respuesta=respuesta_ia)


@router.get("/chat/history/{session_id}")
def obtener_historial_chat(session_id: str, current_user: UsuarioInDB = Depends(obtener_usuario_actual)):
    historial = main.chats_db.get(session_id, [])
    
    registrar_log_json(f"/api/chat/history/{session_id}", "GET", current_user.id, {"mensajes_devueltos": len(historial)})
    return {"session_id": session_id, "historial": historial}


@router.get("/search")
def buscar_en_notas_ia(q: str = Query(..., min_length=1), current_user: UsuarioInDB = Depends(obtener_usuario_actual)):
    termino = q.lower()
    

    resultados = [
        {"id": n["id"], "titulo": n["titulo"], "contenido": n["contenido"]}
        for n in main.notas_db.values()
        if n["usuario_id"] == current_user.id and (termino in n["titulo"].lower() or termino in n["contenido"].lower())
    ]
    
    registrar_log_json("/api/search", "GET", current_user.id, {"query": q, "resultados_encontrados": len(resultados)})
    return {"query": q, "resultados": resultados}


@router.get("/context")
def obtener_contexto_api(current_user: UsuarioInDB = Depends(obtener_usuario_actual)):

    total_notas = sum(1 for n in main.notas_db.values() if n["usuario_id"] == current_user.id)
    
    capacidades = {
        "descripcion": "API de gestión de conocimiento diseñada para consumo de agentes de IA (RAG listo).",
        "capacidades": [
            "Búsqueda semántica/texto indexado en notas de usuario usando /api/search.",
            "Persistencia de conversación conversacional por sesión con /api/chat.",
            "Capacidad de mutación de notas en el endpoint raíz /notas."
        ],
        "metadatos_usuario": {
            "usuario_autenticado": current_user.email,
            "total_notas_disponibles": total_notas
        }
    }
    
    registrar_log_json("/api/context", "GET", current_user.id, {"total_notas": total_notas})
    return capacidades



@router.post("/resumir/{nota_id}")
def resumir_nota_ia(nota_id: int, current_user: UsuarioInDB = Depends(obtener_usuario_actual)):
    nota_dict = main.notas_db.get(nota_id)
    
    if not nota_dict or nota_dict["usuario_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nota no encontrada")
        
    contenido = nota_dict["contenido"]

    resumen_simulado = f"RESUMEN IA (Simulado): La nota titulada '{nota_dict['titulo']}' trata sobre: {contenido[:60]}... [Generado por Agente IA]"
    
    registrar_log_json(f"/api/resumir/{nota_id}", "POST", current_user.id, {"nota_id": nota_id})
    return {
        "nota_id": nota_id,
        "titulo_original": nota_dict["titulo"],
        "resumen": resumen_simulado
    }