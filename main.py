
from fastapi import FastAPI, Request
from routers import auth, notas
import time
import json

app = FastAPI(
    title="API IA-Ready con Autenticación",
    description="API para gestionar notas y proveer contexto a agentes de IA.",
    version="1.0.0"
)

usuarios_db = {}
notas_db = {}
chats_db = {}


# =====================================================================
# MIDDLEWARE: LOGGING ESTRUCTURADO EN JSON (BONUS 1)
# =====================================================================
@app.middleware("http")
async def log_api_requests(request: Request, call_next):
    # Intercepta exclusivamente las peticiones que se dirigen a /api/
    if request.url.path.startswith("/api/"):
        start_time = time.time()
        
        response = await call_next(request)
        
        process_time = (time.time() - start_time) * 1000
        
        log_data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "duration_ms": round(process_time, 2)
        }
        
        # Imprime el log estructurado en la consola de la terminal
        print(json.dumps(log_data))
        
        return response
        
    # Si la ruta no es de la API (ej: /auth o /notas), continúa sin generar JSON
    return await call_next(request)



app.include_router(auth.router, prefix="/auth", tags=["Autenticación"])

app.include_router(notas.router, prefix="/notas", tags=["Notas"])

# 3. Rutas del Bonus (/api/context y /api/resumir/{nota_id})
app.include_router(notas.api_bonus_router)


@app.get("/")
def read_root():
    return {"status": "ok", "message": "API de Notas IA-Ready en funcionamiento"}