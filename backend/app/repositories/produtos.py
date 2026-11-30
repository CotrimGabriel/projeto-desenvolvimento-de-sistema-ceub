from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import STATUS_APROVADO, Loja, Produto, Vendedor, produto_categorias


def _consulta_completa():
    return select(Produto).options(joinedload(Produto.loja), selectinload(Produto.categorias))


def _consulta_vitrine():
    """Só produtos de lojas cujo vendedor está aprovado."""
    return (
        _consulta_completa()
        .join(Produto.loja)
        .join(Vendedor, Vendedor.id == Loja.vendedor_id)
        .where(Vendedor.status_vendedor == STATUS_APROVADO)
    )


def listar_vitrine(db: Session, categoria_id: int | None = None, busca: str | None = None) -> list[Produto]:
    consulta = _consulta_vitrine()
    if categoria_id is not None:
        consulta = consulta.where(
            Produto.id.in_(select(produto_categorias.c.produto_id).where(produto_categorias.c.categoria_id == categoria_id))
        )
    if busca:
        # Escapa % e _ para a busca ser literal, e não um padrão do LIKE.
        literal = busca.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        consulta = consulta.where(Produto.nome.ilike(f"%{literal}%", escape="\\"))
    return list(db.scalars(consulta).unique())


def buscar_na_vitrine(db: Session, produto_id: int) -> Produto | None:
    return db.scalars(_consulta_vitrine().where(Produto.id == produto_id)).first()


def buscar_varios_na_vitrine(db: Session, produto_ids: list[int]) -> list[Produto]:
    return list(db.scalars(_consulta_vitrine().where(Produto.id.in_(produto_ids))).unique())


def listar_da_loja(db: Session, loja_id: int) -> list[Produto]:
    consulta = _consulta_completa().where(Produto.loja_id == loja_id).order_by(Produto.id)
    return list(db.scalars(consulta).unique())


def buscar_da_loja(db: Session, loja_id: int, produto_id: int) -> Produto | None:
    """Busca o produto só dentro da loja informada: é o que impede um vendedor de mexer no produto de outro."""
    consulta = _consulta_completa().where(Produto.id == produto_id, Produto.loja_id == loja_id)
    return db.scalars(consulta).first()


def contar_por_loja(db: Session) -> dict[int, int]:
    consulta = select(Produto.loja_id, func.count(Produto.id)).group_by(Produto.loja_id)
    return {loja_id: quantidade for loja_id, quantidade in db.execute(consulta)}


def adicionar(db: Session, produto: Produto) -> Produto:
    db.add(produto)
    db.flush()
    return produto


def remover(db: Session, produto: Produto):
    db.delete(produto)
    db.flush()
