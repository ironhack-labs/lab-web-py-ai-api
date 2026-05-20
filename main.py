import time
import json
import logging
from fastapi import FastAPI, Request
from routers import auth, notas, ia

app = FastAPI(
    title="API IA-ready con Autenticación",
    description="Estructura modular con seguridad JWT y endpoints preparados para agentes de IA.",
    version="1.0.0"
)

# Configuración básica del logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api_logger")

# Middleware para Logging estructurado en JSON (Solo para rutas /api/)
@app.middleware("http")
async def logging_json_middleware(request: Request, call_next):
    # Si la petición no va a /api/, pasa de largo sin loguear en JSON
    if not request.url.path.startswith("/api"):
        return await call_next(request)
        
    inicio_tiempo = time.time()
    response = await call_next(request)
    tiempo_ejecucion = time.time() - inicio_tiempo
    
    # Crear estructura del log en formato diccionario
    log_data = {
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
        "metodo": request.method,
        "ruta": request.url.path,
        "status_code": response.status_code,
        "duracion_segundos": round(tiempo_ejecucion, 4)
    }
    
    # Imprimir el log como un string JSON limpio
    logger.info(json.dumps(log_data))
    
    return response

# Inclusión de enrutadores
app.include_router(auth.router)
app.include_router(notas.router)
app.include_router(ia.router)

@app.get("/")
def ruta_raiz():
    return {"mensaje": "API activa. Accede a /docs para ver la documentación de Swagger."}