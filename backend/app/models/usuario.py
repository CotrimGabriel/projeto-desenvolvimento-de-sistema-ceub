from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.visitante import agora

if TYPE_CHECKING:
    from app.models.loja import Loja

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_SUSPENSO = "suspenso"
STATUS_VENDEDOR = (STATUS_PENDENTE, STATUS_APROVADO, STATUS_SUSPENSO)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    senha_hash: Mapped[str] = mapped_column(String(100), nullable=False)
    papel: Mapped[str] = mapped_column(String(20), nullable=False)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=agora)

    __mapper_args__ = {"polymorphic_on": papel}


class Cliente(Usuario):
    __mapper_args__ = {"polymorphic_identity": "cliente"}


class Vendedor(Cliente):
    status_vendedor: Mapped[str | None] = mapped_column(String(20), nullable=True)
    loja: Mapped["Loja"] = relationship(back_populates="vendedor", uselist=False, cascade="all, delete-orphan")

    __mapper_args__ = {"polymorphic_identity": "vendedor"}

    @property
    def aprovado(self) -> bool:
        return self.status_vendedor == STATUS_APROVADO


class Administrador(Usuario):
    __mapper_args__ = {"polymorphic_identity": "administrador"}


PAPEIS = {"cliente": Cliente, "vendedor": Vendedor, "administrador": Administrador}
