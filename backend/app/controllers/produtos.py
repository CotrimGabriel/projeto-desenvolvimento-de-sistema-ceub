from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import conversores
from app.core.dependencies import obter_sessao, obter_visitante
from app.models import Visitante
from app.schemas.produto import ProdutoResposta
from app.services import vitrine

router = APIRouter(prefix="/api/produtos", tags=["Produtos"])


@router.get(
    "",
    response_model=list[ProdutoResposta],
    summary="Lista a vitrine na ordem de prioridade do visitante",
    description="Só traz produtos de vendedores aprovados. O filtro e a busca só filtram; a ordem vem do taggeamento.",
)
def listar_produtos(
    categoria_id: int | None = Query(default=None, description="Mostra só os produtos com esta categoria"),
    busca: str | None = Query(default=None, max_length=100, description="Parte do nome do produto"),
    visitante: Visitante = Depends(obter_visitante),
    db: Session = Depends(obter_sessao),
):
    return [conversores.produto(produto) for produto in vitrine.listar_vitrine(db, visitante, categoria_id, busca)]
