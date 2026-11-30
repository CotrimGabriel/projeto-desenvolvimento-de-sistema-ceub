from datetime import datetime

from pydantic import BaseModel

from app.schemas.comum import Texto


class LojaResposta(BaseModel):
    id: int
    nome: str
    descricao: str
    status: str


class LojaEntrada(BaseModel):
    nome: Texto(2, 100)
    descricao: Texto(0, 1000) = ""


class VendedorResposta(BaseModel):
    id: int
    usuario: str
    nome: str
    status: str
    loja_id: int | None
    loja: str | None
    quantidade_produtos: int
    criado_em: datetime
