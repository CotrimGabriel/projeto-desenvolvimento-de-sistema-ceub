import uuid

from sqlalchemy.orm import Session

from app.models import Visitante
from app.repositories import visitantes as repositorio


def obter_ou_criar(db: Session, visitante_id: str | None) -> tuple[Visitante, bool]:
    """Devolve o visitante do cookie, ou cria um novo. O booleano diz se ele foi criado agora."""
    visitante = repositorio.buscar(db, visitante_id) if visitante_id else None
    if visitante is not None:
        return visitante, False
    visitante = repositorio.criar(db, str(uuid.uuid4()))
    db.commit()
    return visitante, True
