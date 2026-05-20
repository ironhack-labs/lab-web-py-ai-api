from fastapi import FastAPI
from routers import auth as auth_router
from routers import notas as notas_router
from routers import ia as ia_router

app = FastAPI(
    title="API IA-ready con autenticación",
    description="API completa con JWT y endpoints para agentes de IA",
    version="1.0"
)

app.include_router(auth_router.router)
app.include_router(notas_router.router)
app.include_router(ia_router.router)