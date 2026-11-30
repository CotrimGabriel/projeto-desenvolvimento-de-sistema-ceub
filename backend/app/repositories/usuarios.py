from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Administrador


def buscar_administrador(db: Session, usuario: str) -> Administrador | None:
    return db.scalars(select(Administrador).where(Administrador.usuario == usuario)).first()


def existe_administrador(db: Session) -> bool:
    return db.scalars(select(Administrador.id).limit(1)).first() is not None


def adicionar(db: Session, objeto):
    db.add(objeto)
    db.flush()
    return objeto
