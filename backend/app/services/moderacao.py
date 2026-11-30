"""Moderação de vendedores pelo administrador."""

from sqlalchemy.orm import Session

from app.core.excecoes import Conflito, DadosInvalidos, NaoEncontrado
from app.models import STATUS_APROVADO, STATUS_PENDENTE, STATUS_SUSPENSO, STATUS_VENDEDOR, Vendedor
from app.repositories import produtos as repositorio_produtos
from app.repositories import usuarios as repositorio_usuarios

# Para cada ação: de quais status ela pode partir e para qual status leva.
TRANSICOES = {
    "aprovar": ({STATUS_PENDENTE}, STATUS_APROVADO),
    "suspender": ({STATUS_PENDENTE, STATUS_APROVADO}, STATUS_SUSPENSO),
    "reativar": ({STATUS_SUSPENSO}, STATUS_APROVADO),
}


def listar_vendedores(db: Session, status: str | None = None) -> list[tuple[Vendedor, int]]:
    if status is not None and status not in STATUS_VENDEDOR:
        raise DadosInvalidos(f"Status inválido. Use: {', '.join(STATUS_VENDEDOR)}")
    quantidades = repositorio_produtos.contar_por_loja(db)
    return [
        (vendedor, quantidades.get(vendedor.loja.id, 0) if vendedor.loja else 0)
        for vendedor in repositorio_usuarios.listar_vendedores(db, status)
    ]


def _buscar(db: Session, vendedor_id: int) -> Vendedor:
    vendedor = repositorio_usuarios.buscar_vendedor(db, vendedor_id)
    if vendedor is None:
        raise NaoEncontrado("Vendedor não encontrado")
    return vendedor


def mudar_status(db: Session, vendedor_id: int, acao: str) -> tuple[Vendedor, int]:
    origens, destino = TRANSICOES[acao]
    vendedor = _buscar(db, vendedor_id)
    if vendedor.status_vendedor not in origens:
        raise Conflito(f"Não é possível {acao} um vendedor com status {vendedor.status_vendedor}")
    vendedor.status_vendedor = destino
    db.commit()
    return vendedor, repositorio_produtos.contar_por_loja(db).get(vendedor.loja.id, 0)


def remover(db: Session, vendedor_id: int):
    """Apaga o vendedor, a loja e os produtos dele (cascata)."""
    repositorio_usuarios.remover(db, _buscar(db, vendedor_id))
    db.commit()
