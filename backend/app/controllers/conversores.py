"""Convertem entidades do banco nos schemas de resposta da API."""

from app.models import Categoria, Loja, Produto, Usuario, Vendedor
from app.schemas.auth import UsuarioResposta
from app.schemas.categoria import CategoriaResposta
from app.schemas.loja import LojaResposta, VendedorResposta
from app.schemas.produto import CategoriaResumo, ProdutoResposta


def usuario(conta: Usuario) -> UsuarioResposta:
    vendedor = conta if isinstance(conta, Vendedor) else None
    return UsuarioResposta(
        id=conta.id,
        usuario=conta.usuario,
        nome=conta.nome,
        papel=conta.papel,
        status_vendedor=vendedor.status_vendedor if vendedor else None,
        loja=vendedor.loja.nome if vendedor and vendedor.loja else None,
    )


def produto(item: Produto) -> ProdutoResposta:
    return ProdutoResposta(
        id=item.id,
        nome=item.nome,
        preco=item.preco,
        imagem=item.imagem,
        descricao=item.descricao,
        loja_id=item.loja_id,
        loja=item.loja.nome,
        categorias=[CategoriaResumo(id=categoria.id, nome=categoria.nome) for categoria in item.categorias],
    )


def categoria(item: Categoria, quantidade_produtos: int) -> CategoriaResposta:
    return CategoriaResposta(id=item.id, nome=item.nome, quantidade_produtos=quantidade_produtos)


def loja(item: Loja) -> LojaResposta:
    return LojaResposta(id=item.id, nome=item.nome, descricao=item.descricao, status=item.vendedor.status_vendedor)


def vendedor(item: Vendedor, quantidade_produtos: int) -> VendedorResposta:
    return VendedorResposta(
        id=item.id,
        usuario=item.usuario,
        nome=item.nome,
        status=item.status_vendedor,
        loja_id=item.loja.id if item.loja else None,
        loja=item.loja.nome if item.loja else None,
        quantidade_produtos=quantidade_produtos,
        criado_em=item.criado_em,
    )
