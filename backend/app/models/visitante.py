from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.categoria import Categoria


def agora() -> datetime:
    return datetime.now(timezone.utc)


class Visitante(Base):
    """Visitante anônimo, identificado pelo cookie visitante_id."""

    __tablename__ = "visitantes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=agora)


class Interesse(Base):
    """Pontos de uma categoria para um visitante (um ponto por clique)."""

    __tablename__ = "interesses"

    visitante_id: Mapped[str] = mapped_column(ForeignKey("visitantes.id", ondelete="CASCADE"), primary_key=True)
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id", ondelete="CASCADE"), primary_key=True)
    cliques: Mapped[int] = mapped_column(Integer, nullable=False)
    ultimo_clique: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    categoria: Mapped[Categoria] = relationship()
