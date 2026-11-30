"""Minha loja: o vendedor aprovado edita a loja e faz o CRUD dos próprios produtos."""

import re

from sqlalchemy.orm import Session

from app.core.excecoes import DadosInvalidos, NaoEncontrado
from app.models import Loja, Produto, Vendedor
from app.repositories import produtos as repositorio_produtos
from app.services import categorias as servico_categorias

TAMANHO_MAXIMO_EMOJI = 16
PADRAO_URL = re.compile(r"^https?://\S+$")


def ver_loja(vendedor: Vendedor) -> Loja:
    return vendedor.loja


def atualizar_loja(db: Session, vendedor: Vendedor, nome: str, descricao: str) -> Loja:
    vendedor.loja.nome = nome
    vendedor.loja.descricao = descricao
    db.commit()
    return vendedor.loja


def listar_produtos(db: Session, vendedor: Vendedor) -> list[Produto]:
    return repositorio_produtos.listar_da_loja(db, vendedor.loja.id)


def _validar_imagem(imagem: str):
    if not PADRAO_URL.match(imagem) and len(imagem) > TAMANHO_MAXIMO_EMOJI:
        raise DadosInvalidos("A imagem deve ser um emoji ou uma URL que comece com http:// ou https://")


def _preencher(db: Session, produto: Produto, dados: dict) -> Produto:
    _validar_imagem(dados["imagem"])
    produto.nome = dados["nome"]
    produto.preco = round(dados["preco"], 2)
    produto.imagem = dados["imagem"]
    produto.descricao = dados.get("descricao", "")
    produto.categorias = servico_categorias.validar_ids(db, dados.get("categoria_ids", []))
    return produto


def _buscar_meu_produto(db: Session, vendedor: Vendedor, produto_id: int) -> Produto:
    # A busca é feita só dentro da loja do vendedor: produto de outra loja dá 404.
    produto = repositorio_produtos.buscar_da_loja(db, vendedor.loja.id, produto_id)
    if produto is None:
        raise NaoEncontrado("Produto não encontrado na sua loja")
    return produto


def criar_produto(db: Session, vendedor: Vendedor, dados: dict) -> Produto:
    produto = _preencher(db, Produto(loja_id=vendedor.loja.id), dados)
    repositorio_produtos.adicionar(db, produto)
    db.commit()
    return _buscar_meu_produto(db, vendedor, produto.id)


def atualizar_produto(db: Session, vendedor: Vendedor, produto_id: int, dados: dict) -> Produto:
    produto = _preencher(db, _buscar_meu_produto(db, vendedor, produto_id), dados)
    db.commit()
    return produto


def remover_produto(db: Session, vendedor: Vendedor, produto_id: int):
    repositorio_produtos.remover(db, _buscar_meu_produto(db, vendedor, produto_id))
    db.commit()
