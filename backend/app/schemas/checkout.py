from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.comum import Texto


class ItemPedido(BaseModel):
    produto_id: int
    quantidade: int = Field(ge=1, le=99)


class EnderecoEntrada(BaseModel):
    destinatario: Texto(3, 100)
    cep: Texto(8, 9, r"^\d{5}-?\d{3}$")
    rua: Texto(2, 150)
    numero: Texto(1, 10)
    complemento: Texto(0, 100) = ""
    cidade: Texto(2, 100)
    uf: Texto(2, 2, r"^[A-Za-z]{2}$")


class CheckoutEntrada(BaseModel):
    """Checkout demonstrativo. Não existe campo para dados de cartão: qualquer campo
    a mais é recusado (extra="forbid"), para nada sensível chegar ao servidor."""

    model_config = ConfigDict(extra="forbid")

    itens: list[ItemPedido] = Field(min_length=1, max_length=100)
    endereco: EnderecoEntrada
    forma_pagamento: Literal["cartao", "pix", "boleto"]


class PedidoResposta(BaseModel):
    numero_pedido: str
    quantidade_itens: int
    total: float
    forma_pagamento: str
    aviso: str
