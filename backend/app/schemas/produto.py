from pydantic import BaseModel


class ProdutoResposta(BaseModel):
    id: int
    nome: str
    preco: float
    emoji: str
    categoria_id: int
    categoria: str
