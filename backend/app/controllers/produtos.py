from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import obter_sessao, obter_visitante
from app.models import Visitante
from app.schemas.produto import ProdutoResposta
from app.services import vitrine

router = APIRouter(prefix="/api/produtos", tags=["Produtos"])


@router.get("", response_model=list[ProdutoResposta], summary="Lista os produtos pela prioridade do visitante")
def listar_produtos(visitante: Visitante = Depends(obter_visitante), db: Session = Depends(obter_sessao)):
    return [
        ProdutoResposta(
            id=produto.id,
            nome=produto.nome,
            preco=produto.preco,
            emoji=produto.emoji,
            categoria_id=produto.categoria_id,
            categoria=produto.categoria.nome,
        )
        for produto in vitrine.listar_vitrine(db, visitante)
    ]
