from fastapi import FastAPI
from routers import auth, notas, ia

app = FastAPI(
    title="API IA Ready",
    description="Sistema de notas con autenticación JWT",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(notas.router)
app.include_router(ia.router)


@app.get("/")
def root():
    return {
        "mensaje": "API funcionando correctamente"
    }