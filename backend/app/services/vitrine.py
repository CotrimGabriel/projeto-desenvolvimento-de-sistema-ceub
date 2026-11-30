"""Vitrine e taggeamento: ordena os produtos pelo ranking de categorias do visitante."""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.excecoes import NaoEncontrado
from app.models import Interesse, Produto, Visitante
from app.repositories import produtos as repositorio_produtos
from app.repositories import visitantes as repositorio_visitantes

SEM_CATEGORIA = 10**9


def ranking(db: Session, visitante: Visitante) -> list[Interesse]:
    """Mais cliques primeiro; no empate, a categoria clicada mais recentemente."""
    return repositorio_visitantes.listar_interesses(db, visitante.id)


def ordenar(produtos: list[Produto], interesses: list[Interesse]) -> list[Produto]:
    """A posição do produto é a da sua categoria mais bem colocada no ranking.
    Produtos sem categoria ranqueada vêm depois, agrupados pela primeira categoria."""
    posicoes = {interesse.categoria_id: indice for indice, interesse in enumerate(interesses)}
    sem_ranking = len(posicoes)

    def chave(produto: Produto):
        ids = [categoria.id for categoria in produto.categorias]
        ranqueadas = [posicoes[categoria_id] for categoria_id in ids if categoria_id in posicoes]
        if ranqueadas:
            return (min(ranqueadas), 0, produto.id)
        return (sem_ranking, min(ids, default=SEM_CATEGORIA), produto.id)

    return sorted(produtos, key=chave)


def listar_vitrine(
    db: Session, visitante: Visitante, categoria_id: int | None = None, busca: str | None = None
) -> list[Produto]:
    # O filtro e a busca só escolhem os produtos; quem ordena é o taggeamento.
    produtos = repositorio_produtos.listar_vitrine(db, categoria_id, (busca or "").strip() or None)
    return ordenar(produtos, ranking(db, visitante))


def registrar_clique(db: Session, visitante: Visitante, produto_id: int) -> list[Interesse]:
    produto = repositorio_produtos.buscar_na_vitrine(db, produto_id)
    if produto is None:
        raise NaoEncontrado("Produto não encontrado")
    # Um clique soma 1 ponto a cada categoria (tag) do produto.
    categoria_ids = [categoria.id for categoria in produto.categorias]
    repositorio_visitantes.somar_cliques(db, visitante.id, categoria_ids, datetime.now(timezone.utc))
    db.commit()
    return ranking(db, visitante)
