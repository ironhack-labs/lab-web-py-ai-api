# main.py
from fastapi import FastAPI
import uvicorn
from routers import auth, notas, ia 

# Inicializamos la app con metadatos útiles para la documentación
app = FastAPI(
    title="API IA-Ready: Sistema de Notas",
    description="API con autenticación JWT diseñada para ser consumida por agentes de IA.",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(notas.router)
app.include_router(ia.router)

# Endpoint de comprobación (Health Check)
@app.get("/")
def leer_raiz():
    return {"ok": True, "mensaje": "API de Notas en línea. Todo listo."}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)