# Punto de entrada de la aplicación.
# Crea la instancia de FastAPI y registra todos los routers.

from fastapi import FastAPI
from config import PORT
from routers import auth, notas, ia

app = FastAPI(
    title="API IA-ready con autenticación",
    description="API de notas con JWT y endpoints listos para agentes IA",
    version="1.0.0"
)

# ─────────────────────────────────────────────
# Registro de routers
# Cada router tiene su prefijo y su tag para la documentación
# ─────────────────────────────────────────────
app.include_router(auth.router,  prefix="/auth",  tags=["Autenticación"])
app.include_router(notas.router, prefix="/notas", tags=["Notas"])
app.include_router(ia.router,    prefix="/api",   tags=["IA"])

@app.get("/")
def root():
    return {
        "mensaje": "API IA-ready con autenticación JWT 🚀",
        "docs": "/docs"
    }