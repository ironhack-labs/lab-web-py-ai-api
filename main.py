from fastapi import FastAPI
from routers import auth, notas

app = FastAPI(
    title="API IA-Ready con Autenticación",
    description="API para gestionar notas y proveer contexto a agentes de IA.",
    version="1.0.0"
)

usuarios_db = {}
notas_db = {}
chats_db = {}

app.include_router(auth.router, prefix="/auth", tags=["Autenticación"])
app.include_router(notas.router, prefix="/notas", tags=["Notas"])

@app.get("/")
def read_root():
    return {"status": "ok", "message": "API de Notas IA-Ready en funcionamiento"}