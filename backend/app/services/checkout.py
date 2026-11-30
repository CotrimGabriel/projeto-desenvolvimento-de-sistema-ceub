"""Checkout DEMONSTRATIVO: confere o carrinho e devolve um número de pedido fictício.
Não cobra nada, não salva o pedido e não recebe dados de cartão."""

import secrets
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.excecoes import DadosInvalidos
from app.models import Cliente
from app.repositories import produtos as repositorio_produtos

AVISO = "Pedido de demonstração: nenhum pagamento foi processado e nada será entregue."


def finalizar(db: Session, cliente: Cliente, itens: list[tuple[int, int]], forma_pagamento: str) -> dict:
    quantidades: dict[int, int] = {}
    for produto_id, quantidade in itens:
        quantidades[produto_id] = quantidades.get(produto_id, 0) + quantidade

    produtos = {produto.id: produto for produto in repositorio_produtos.buscar_varios_na_vitrine(db, list(quantidades))}
    indisponiveis = [produto_id for produto_id in quantidades if produto_id not in produtos]
    if indisponiveis:
        raise DadosInvalidos("Alguns produtos do carrinho não estão mais disponíveis. Remova-os e tente de novo.")

    # O total é calculado com os preços do banco, nunca com os que vieram do navegador.
    total = sum(produtos[produto_id].preco * quantidade for produto_id, quantidade in quantidades.items())
    data = datetime.now(timezone.utc).strftime("%Y%m%d")
    return {
        "numero_pedido": f"LT-{data}-{secrets.token_hex(3).upper()}",
        "quantidade_itens": sum(quantidades.values()),
        "total": round(total, 2),
        "forma_pagamento": forma_pagamento,
        "aviso": AVISO,
    }
