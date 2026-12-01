from pydantic import BaseModel


class CliqueEntrada(BaseModel):
    produto_id: int


class PrioridadeResposta(BaseModel):

    categoria_id: int
    categoria: str
    cliques: int
