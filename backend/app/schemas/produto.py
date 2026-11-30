from pydantic import BaseModel, Field

from app.schemas.comum import Texto


class CategoriaResumo(BaseModel):
    id: int
    nome: str


class ProdutoResposta(BaseModel):
    id: int
    nome: str
    preco: float
    imagem: str
    descricao: str
    loja_id: int
    loja: str
    categorias: list[CategoriaResumo]


class ProdutoEntrada(BaseModel):
    nome: Texto(2, 100)
    preco: float = Field(gt=0, le=1_000_000)
    imagem: Texto(1, 500) = Field(description="Um emoji ou a URL (http/https) de uma imagem")
    descricao: Texto(0, 1000) = ""
    categoria_ids: list[int] = Field(default_factory=list, description="Categorias criadas pelo administrador")
