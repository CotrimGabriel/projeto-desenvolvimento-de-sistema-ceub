from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers import conversores
from app.core.dependencies import obter_sessao
from app.schemas.categoria import CategoriaResposta
from app.services import categorias

router = APIRouter(prefix="/api/categorias", tags=["Categorias"])


@router.get("", response_model=list[CategoriaResposta], summary="Lista as categorias e quantos produtos usam cada uma")
def listar_categorias(db: Session = Depends(obter_sessao)):
    return [conversores.categoria(categoria, quantidade) for categoria, quantidade in categorias.listar(db)]
