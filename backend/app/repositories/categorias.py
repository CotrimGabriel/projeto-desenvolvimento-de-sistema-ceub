from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models import Categoria, Interesse, produto_categorias


def listar_com_contagem(db: Session) -> list[tuple[Categoria, int]]:
    contagem = func.count(produto_categorias.c.produto_id)
    consulta = (
        select(Categoria, contagem)
        .outerjoin(produto_categorias, produto_categorias.c.categoria_id == Categoria.id)
        .group_by(Categoria.id)
        .order_by(Categoria.nome)
    )
    return [(categoria, quantidade) for categoria, quantidade in db.execute(consulta)]


def buscar(db: Session, categoria_id: int) -> Categoria | None:
    return db.get(Categoria, categoria_id)


def buscar_por_nome(db: Session, nome: str) -> Categoria | None:
    return db.scalars(select(Categoria).where(func.lower(Categoria.nome) == nome.lower())).first()


def buscar_varias(db: Session, categoria_ids: list[int]) -> list[Categoria]:
    if not categoria_ids:
        return []
    return list(db.scalars(select(Categoria).where(Categoria.id.in_(categoria_ids))))


def contar_produtos(db: Session, categoria_id: int) -> int:
    consulta = select(func.count()).select_from(produto_categorias).where(produto_categorias.c.categoria_id == categoria_id)
    return db.scalar(consulta) or 0


def adicionar(db: Session, categoria: Categoria) -> Categoria:
    db.add(categoria)
    db.flush()
    return categoria


def remover(db: Session, categoria: Categoria):
    db.execute(delete(produto_categorias).where(produto_categorias.c.categoria_id == categoria.id))
    db.execute(delete(Interesse).where(Interesse.categoria_id == categoria.id))
    db.delete(categoria)
    db.flush()
