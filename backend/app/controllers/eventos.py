from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import obter_sessao, obter_visitante
from app.models import Visitante
from app.schemas.comum import ErroResposta
from app.schemas.evento import CliqueEntrada, PrioridadeResposta
from app.services import vitrine

router = APIRouter(prefix="/api/eventos", tags=["Taggeamento"])


@router.post(
    "/clique",
    response_model=list[PrioridadeResposta],
    summary="Registra o clique em um produto e devolve o ranking do visitante",
    description="Soma 1 ponto a cada categoria do produto clicado.",
    responses={404: {"model": ErroResposta, "description": "Produto não encontrado"}},
)
def registrar_clique(entrada: CliqueEntrada, visitante: Visitante = Depends(obter_visitante), db: Session = Depends(obter_sessao)):
    return [
        PrioridadeResposta(categoria_id=interesse.categoria_id, categoria=interesse.categoria.nome, cliques=interesse.cliques)
        for interesse in vitrine.registrar_clique(db, visitante, entrada.produto_id)
    ]
