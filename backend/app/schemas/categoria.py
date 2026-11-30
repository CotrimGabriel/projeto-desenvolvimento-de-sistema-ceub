from pydantic import BaseModel

from app.schemas.comum import Texto


class CategoriaResposta(BaseModel):
    id: int
    nome: str
    quantidade_produtos: int


class CategoriaEntrada(BaseModel):
    nome: Texto(2, 50)
