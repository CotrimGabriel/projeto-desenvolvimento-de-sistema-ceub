from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import exigir_papel, obter_sessao
from app.models import Cliente
from app.schemas.checkout import CheckoutEntrada, PedidoResposta
from app.schemas.comum import RESPOSTAS_PROTEGIDAS, ErroResposta
from app.services import checkout

router = APIRouter(prefix="/api/checkout", tags=["Checkout (demonstração)"])


@router.post(
    "",
    response_model=PedidoResposta,
    summary="Finaliza uma compra DEMONSTRATIVA (sem pagamento e sem dados de cartão)",
    description="Aceita cliente e vendedor (o vendedor herda do cliente). Devolve um número de pedido fictício.",
    responses={**RESPOSTAS_PROTEGIDAS, 400: {"model": ErroResposta, "description": "Produto indisponível"}},
)
def finalizar_compra(
    entrada: CheckoutEntrada,
    cliente: Cliente = Depends(exigir_papel("cliente")),
    db: Session = Depends(obter_sessao),
):
    itens = [(item.produto_id, item.quantidade) for item in entrada.itens]
    return PedidoResposta(**checkout.finalizar(db, cliente, itens, entrada.forma_pagamento))
