from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.produto import Produto
    from app.models.usuario import Vendedor


class Loja(Base):
    __tablename__ = "lojas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vendedor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, unique=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    descricao: Mapped[str] = mapped_column(Text, nullable=False, default="")

    vendedor: Mapped["Vendedor"] = relationship(back_populates="loja")
    produtos: Mapped[list["Produto"]] = relationship(back_populates="loja", cascade="all, delete-orphan")
