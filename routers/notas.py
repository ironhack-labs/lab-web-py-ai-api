from fastapi import APIRouter, Depends
from auth.jwt import get_current_user

router = APIRouter(
    prefix="/notas",
    tags=["Notas"]
)


@router.get("/")
def listar_notas(
    usuario = Depends(get_current_user)
):

    return {
        "mensaje": "Ruta protegida",
        "usuario": usuario
    }