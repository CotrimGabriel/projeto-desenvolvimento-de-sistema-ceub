from typing import TYPE_CHECKING

from sqlalchemy import Column, Float, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.categoria import Categoria

if TYPE_CHECKING:
    from app.models.loja import Loja

# Relação N:N entre produtos e categorias (as "tags" do produto).
# O ON DELETE CASCADE faz a tag sumir do produto quando a categoria é removida.
produto_categorias = Table(
    "produto_categorias",
    Base.metadata,
    Column("produto_id", ForeignKey("produtos.id", ondelete="CASCADE"), primary_key=True),
    Column("categoria_id", ForeignKey("categorias.id", ondelete="CASCADE"), primary_key=True),
)


class Produto(Base):
    __tablename__ = "produtos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    loja_id: Mapped[int] = mapped_column(ForeignKey("lojas.id", ondelete="CASCADE"), nullable=False, index=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    preco: Mapped[float] = mapped_column(Float, nullable=False)
    imagem: Mapped[str] = mapped_column(String(500), nullable=False)  # um emoji ou a URL de uma imagem
    descricao: Mapped[str] = mapped_column(Text, nullable=False, default="")

    loja: Mapped["Loja"] = relationship(back_populates="produtos")
    categorias: Mapped[list[Categoria]] = relationship(
        secondary=produto_categorias, order_by=Categoria.nome, passive_deletes=True
    )
