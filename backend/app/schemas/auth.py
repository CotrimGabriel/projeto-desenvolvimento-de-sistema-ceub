from pydantic import BaseModel

from app.schemas.comum import Texto

PADRAO_USUARIO = r"^[A-Za-z0-9._-]+$"


class UsuarioResposta(BaseModel):
    id: int
    usuario: str
    nome: str
    papel: str
    status_vendedor: str | None = None
    loja: str | None = None


class TokenResposta(BaseModel):
    access_token: str
    token_type: str
    usuario: UsuarioResposta


class CadastroClienteEntrada(BaseModel):
    nome: Texto(2, 100)
    usuario: Texto(3, 50, PADRAO_USUARIO)
    senha: Texto(6, 72)


class CadastroVendedorEntrada(CadastroClienteEntrada):
    """O cadastro do vendedor é o do cliente com o nome da loja a mais."""

    nome_loja: Texto(2, 100)
