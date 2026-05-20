import json
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from routers import auth, notas, ia

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(title="AI-Ready Notes API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        log_entry = {
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
        }
        logger.info(json.dumps(log_entry))
    return response


app.include_router(auth.router)
app.include_router(notas.router)
app.include_router(ia.router)


@app.get("/")
def root():
    return {"mensaje": "AI-Ready Notes API", "docs": "/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
