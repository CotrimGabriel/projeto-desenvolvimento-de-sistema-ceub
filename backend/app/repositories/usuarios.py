from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Administrador, Usuario, Vendedor


def buscar_por_id(db: Session, usuario_id: int) -> Usuario | None:
    return db.get(Usuario, usuario_id)


def buscar_por_login(db: Session, usuario: str) -> Usuario | None:
    return db.scalars(select(Usuario).where(func.lower(Usuario.usuario) == usuario.lower())).first()


def existe_administrador(db: Session) -> bool:
    return db.scalars(select(Administrador.id).limit(1)).first() is not None


def buscar_vendedor(db: Session, vendedor_id: int) -> Vendedor | None:
    return db.get(Vendedor, vendedor_id)


def listar_vendedores(db: Session, status: str | None = None) -> list[Vendedor]:
    consulta = select(Vendedor).options(selectinload(Vendedor.loja)).order_by(Vendedor.criado_em, Vendedor.id)
    if status:
        consulta = consulta.where(Vendedor.status_vendedor == status)
    return list(db.scalars(consulta))


def adicionar(db: Session, usuario: Usuario) -> Usuario:
    db.add(usuario)
    db.flush()
    return usuario


def remover(db: Session, usuario: Usuario):
    db.delete(usuario)
    db.flush()
