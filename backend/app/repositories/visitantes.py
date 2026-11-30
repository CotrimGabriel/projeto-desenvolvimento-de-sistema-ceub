from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import Interesse, Visitante


def buscar(db: Session, visitante_id: str) -> Visitante | None:
    return db.get(Visitante, visitante_id)


def criar(db: Session, visitante_id: str) -> Visitante:
    visitante = Visitante(id=visitante_id)
    db.add(visitante)
    db.flush()
    return visitante


def listar_interesses(db: Session, visitante_id: str) -> list[Interesse]:
    """Ranking do visitante: mais cliques primeiro; no empate, o clique mais recente."""
    consulta = (
        select(Interesse)
        .where(Interesse.visitante_id == visitante_id)
        .order_by(Interesse.cliques.desc(), Interesse.ultimo_clique.desc())
    )
    return list(db.scalars(consulta))


def somar_cliques(db: Session, visitante_id: str, categoria_ids: list[int], momento: datetime):
    """Upsert: soma 1 ponto a cada categoria, criando a linha se ainda não existir."""
    if not categoria_ids:
        return
    comando = insert(Interesse).values(
        [
            {"visitante_id": visitante_id, "categoria_id": categoria_id, "cliques": 1, "ultimo_clique": momento}
            for categoria_id in categoria_ids
        ]
    )
    comando = comando.on_conflict_do_update(
        index_elements=["visitante_id", "categoria_id"],
        set_={"cliques": Interesse.cliques + 1, "ultimo_clique": momento},
    )
    db.execute(comando)


def apagar_interesses(db: Session, visitante_id: str):
    db.query(Interesse).filter(Interesse.visitante_id == visitante_id).delete()
