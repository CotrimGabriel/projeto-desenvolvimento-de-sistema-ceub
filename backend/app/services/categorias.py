"""Categorias (tags). Só o administrador cria, renomeia ou remove."""

from sqlalchemy.orm import Session

from app.core.excecoes import Conflito, DadosInvalidos, NaoEncontrado
from app.models import Categoria
from app.repositories import categorias as repositorio


def listar(db: Session) -> list[tuple[Categoria, int]]:
    return repositorio.listar_com_contagem(db)


def _buscar(db: Session, categoria_id: int) -> Categoria:
    categoria = repositorio.buscar(db, categoria_id)
    if categoria is None:
        raise NaoEncontrado("Categoria não encontrada")
    return categoria


def _garantir_nome_livre(db: Session, nome: str, ignorar_id: int | None = None):
    existente = repositorio.buscar_por_nome(db, nome)
    if existente is not None and existente.id != ignorar_id:
        raise Conflito(f'Já existe a categoria "{existente.nome}"')


def criar(db: Session, nome: str) -> tuple[Categoria, int]:
    _garantir_nome_livre(db, nome)
    categoria = repositorio.adicionar(db, Categoria(nome=nome))
    db.commit()
    return categoria, 0


def renomear(db: Session, categoria_id: int, nome: str) -> tuple[Categoria, int]:
    categoria = _buscar(db, categoria_id)
    _garantir_nome_livre(db, nome, ignorar_id=categoria.id)
    categoria.nome = nome
    db.commit()
    return categoria, repositorio.contar_produtos(db, categoria.id)


def remover(db: Session, categoria_id: int):
    categoria = _buscar(db, categoria_id)
    repositorio.remover(db, categoria)
    db.commit()


def validar_ids(db: Session, categoria_ids: list[int]) -> list[Categoria]:
    """Garante que o vendedor só use categorias que já existem."""
    ids = list(dict.fromkeys(categoria_ids))
    categorias = repositorio.buscar_varias(db, ids)
    if len(categorias) != len(ids):
        raise DadosInvalidos("Uma ou mais categorias não existem")
    return categorias
