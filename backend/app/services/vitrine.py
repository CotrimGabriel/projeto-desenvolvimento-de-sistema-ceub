from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.excecoes import NaoEncontrado
from app.models import Interesse, Produto, Visitante
from app.repositories import produtos as repositorio_produtos
from app.repositories import visitantes as repositorio_visitantes


def ranking(db: Session, visitante: Visitante) -> list[Interesse]:
    return repositorio_visitantes.listar_interesses(db, visitante.id)


def listar_vitrine(db: Session, visitante: Visitante) -> list[Produto]:
    posicoes = {interesse.categoria_id: indice for indice, interesse in enumerate(ranking(db, visitante))}
    return sorted(
        repositorio_produtos.listar(db),
        key=lambda produto: (posicoes.get(produto.categoria_id, len(posicoes)), produto.categoria_id, produto.id),
    )


def registrar_clique(db: Session, visitante: Visitante, produto_id: int) -> list[Interesse]:
    produto = repositorio_produtos.buscar(db, produto_id)
    if produto is None:
        raise NaoEncontrado("Produto não encontrado")
    repositorio_visitantes.somar_cliques(db, visitante.id, [produto.categoria_id], datetime.now(timezone.utc))
    db.commit()
    return ranking(db, visitante)


def limpar_tags(db: Session, visitante: Visitante):
    repositorio_visitantes.apagar_interesses(db, visitante.id)
    db.commit()
