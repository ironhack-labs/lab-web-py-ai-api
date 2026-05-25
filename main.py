import json
import time
import logging
from fastapi import FastAPI, Request
from routers import auth, notas, ia
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="API IA-ready con autenticación",
    description="Sistema de notas con autenticación JWT y endpoints listos para agentes de IA",
    version="1.0.0",
)


@app.middleware("http")
async def log_api_requests(request: Request, call_next):
    """Logging estructurado en JSON para rutas /api/."""
    start = time.time()
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        log_data = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "method": request.method,
            "path": request.url.path,
            "query": str(request.query_params) or None,
            "status_code": response.status_code,
            "duration_ms": round((time.time() - start) * 1000, 2),
        }
        logger.info(json.dumps(log_data))
    return response


app.include_router(auth.router)
app.include_router(notas.router)
app.include_router(ia.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "mensaje": "API IA-ready con autenticación",
        "docs": "/docs",
        "redoc": "/redoc",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=settings.port, reload=True)
