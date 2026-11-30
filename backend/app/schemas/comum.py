from typing import Annotated

from pydantic import BaseModel, StringConstraints


class ErroResposta(BaseModel):
    detail: str


def Texto(minimo: int = 1, maximo: int = 100, padrao: str | None = None):
    """Atalho para um texto com espaços das pontas removidos e tamanho limitado."""
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=minimo, max_length=maximo, pattern=padrao)]


# Respostas de erro reaproveitadas na documentação do Swagger.
RESPOSTA_401 = {401: {"model": ErroResposta, "description": "Sessão inválida ou expirada"}}
RESPOSTA_403 = {403: {"model": ErroResposta, "description": "Papel sem permissão para esta rota"}}
RESPOSTA_404 = {404: {"model": ErroResposta, "description": "Registro não encontrado"}}
RESPOSTA_409 = {409: {"model": ErroResposta, "description": "Conflito com o estado atual"}}
RESPOSTAS_PROTEGIDAS = {**RESPOSTA_401, **RESPOSTA_403}
