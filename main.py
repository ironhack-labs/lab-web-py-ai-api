import json
import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from routers import auth, notas, ia

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-ia-ready")

app = FastAPI(
    title="Lab API IA-ready con autenticación",
    description="API con JWT, CRUD de notas y endpoints preparados para agentes IA.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def logging_api_middleware(request: Request, call_next):
    inicio = time.time()

    response = await call_next(request)

    duracion_ms = round((time.time() - inicio) * 1000, 2)

    if request.url.path.startswith("/api/"):
        log_data = {
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "duration_ms": duracion_ms
        }

        logger.info(json.dumps(log_data, ensure_ascii=False))

    return response


app.include_router(auth.router)
app.include_router(notas.router)
app.include_router(ia.router)


@app.get("/")
def home():
    return {
        "mensaje": "API IA-ready funcionando",
        "documentacion": "/docs",
        "rutas_principales": [
            "POST /auth/registro",
            "POST /auth/login",
            "GET /notas",
            "POST /api/chat",
            "GET /api/context"
        ]
    }