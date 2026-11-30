from pydantic import BaseModel


class CliqueEntrada(BaseModel):
    produto_id: int


class PrioridadeResposta(BaseModel):
    """Uma linha do ranking do visitante. Não aparece mais na tela, mas a API
    devolve o ranking no clique para facilitar testes pelo Swagger ou curl."""

    categoria_id: int
    categoria: str
    cliques: int
