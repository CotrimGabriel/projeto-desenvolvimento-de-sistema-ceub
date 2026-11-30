from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import conversores
from app.core.dependencies import obter_sessao, vendedor_aprovado
from app.models import Vendedor
from app.schemas.comum import RESPOSTA_404, RESPOSTAS_PROTEGIDAS, ErroResposta
from app.schemas.loja import LojaEntrada, LojaResposta
from app.schemas.produto import ProdutoEntrada, ProdutoResposta
from app.services import lojas

# Todas as rotas exigem um vendedor APROVADO (cliente, admin ou vendedor pendente/suspenso recebem 403).
router = APIRouter(
    prefix="/api/minha-loja",
    tags=["Minha loja (vendedor)"],
    dependencies=[Depends(vendedor_aprovado)],
    responses=RESPOSTAS_PROTEGIDAS,
)
RESPOSTA_400 = {400: {"model": ErroResposta, "description": "Categoria inexistente ou imagem inválida"}}


@router.get("", response_model=LojaResposta, summary="Mostra a loja do vendedor logado")
def ver_loja(vendedor: Vendedor = Depends(vendedor_aprovado)):
    return conversores.loja(lojas.ver_loja(vendedor))


@router.put("", response_model=LojaResposta, summary="Edita o nome e a descrição da loja")
def editar_loja(entrada: LojaEntrada, vendedor: Vendedor = Depends(vendedor_aprovado), db: Session = Depends(obter_sessao)):
    return conversores.loja(lojas.atualizar_loja(db, vendedor, entrada.nome, entrada.descricao))


@router.get("/produtos", response_model=list[ProdutoResposta], summary="Lista os produtos da minha loja")
def listar_meus_produtos(vendedor: Vendedor = Depends(vendedor_aprovado), db: Session = Depends(obter_sessao)):
    return [conversores.produto(produto) for produto in lojas.listar_produtos(db, vendedor)]


@router.post(
    "/produtos",
    response_model=ProdutoResposta,
    status_code=status.HTTP_201_CREATED,
    summary="Cria um produto na minha loja",
    responses=RESPOSTA_400,
)
def criar_produto(entrada: ProdutoEntrada, vendedor: Vendedor = Depends(vendedor_aprovado), db: Session = Depends(obter_sessao)):
    return conversores.produto(lojas.criar_produto(db, vendedor, entrada.model_dump()))


@router.put(
    "/produtos/{produto_id}",
    response_model=ProdutoResposta,
    summary="Edita um produto da minha loja",
    responses={**RESPOSTA_400, **RESPOSTA_404},
)
def editar_produto(
    produto_id: int,
    entrada: ProdutoEntrada,
    vendedor: Vendedor = Depends(vendedor_aprovado),
    db: Session = Depends(obter_sessao),
):
    return conversores.produto(lojas.atualizar_produto(db, vendedor, produto_id, entrada.model_dump()))


@router.delete(
    "/produtos/{produto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove um produto da minha loja",
    responses=RESPOSTA_404,
)
def remover_produto(produto_id: int, vendedor: Vendedor = Depends(vendedor_aprovado), db: Session = Depends(obter_sessao)):
    lojas.remover_produto(db, vendedor, produto_id)
