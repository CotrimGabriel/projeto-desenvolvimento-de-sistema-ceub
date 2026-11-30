from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import obter_sessao, obter_visitante
from app.models import Interesse, Visitante
from app.schemas.comum import ErroResposta
from app.schemas.evento import CliqueEntrada, PrioridadeResposta
from app.services import vitrine

router = APIRouter(tags=["Tags"])


def montar_prioridades(interesses: list[Interesse]) -> list[PrioridadeResposta]:
    return [
        PrioridadeResposta(categoria_id=interesse.categoria_id, categoria=interesse.categoria.nome, cliques=interesse.cliques)
        for interesse in interesses
    ]


@router.post(
    "/api/eventos/clique",
    response_model=list[PrioridadeResposta],
    summary="Registra o clique em um produto",
    responses={404: {"model": ErroResposta, "description": "Produto não encontrado"}},
)
def registrar_clique(entrada: CliqueEntrada, visitante: Visitante = Depends(obter_visitante), db: Session = Depends(obter_sessao)):
    return montar_prioridades(vitrine.registrar_clique(db, visitante, entrada.produto_id))


@router.get("/api/tags", response_model=list[PrioridadeResposta], summary="Mostra a lista de prioridades do visitante")
def listar_tags(visitante: Visitante = Depends(obter_visitante), db: Session = Depends(obter_sessao)):
    return montar_prioridades(vitrine.ranking(db, visitante))


@router.delete("/api/tags", status_code=status.HTTP_204_NO_CONTENT, summary="Apaga a lista de prioridades do visitante")
def limpar_tags(visitante: Visitante = Depends(obter_visitante), db: Session = Depends(obter_sessao)):
    vitrine.limpar_tags(db, visitante)
