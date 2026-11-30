from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controllers import conversores
from app.core.dependencies import exigir_papel, obter_sessao
from app.schemas.categoria import CategoriaEntrada, CategoriaResposta
from app.schemas.comum import RESPOSTA_404, RESPOSTA_409, RESPOSTAS_PROTEGIDAS
from app.schemas.loja import VendedorResposta
from app.services import categorias, moderacao

# O router inteiro só aceita o administrador.
router = APIRouter(
    prefix="/api/admin",
    dependencies=[Depends(exigir_papel("administrador"))],
    responses=RESPOSTAS_PROTEGIDAS,
)


@router.get("/categorias", response_model=list[CategoriaResposta], summary="Lista as categorias", tags=["Admin: categorias"])
def listar_categorias(db: Session = Depends(obter_sessao)):
    return [conversores.categoria(categoria, quantidade) for categoria, quantidade in categorias.listar(db)]


@router.post(
    "/categorias",
    response_model=CategoriaResposta,
    status_code=status.HTTP_201_CREATED,
    summary="Cria uma categoria (nomes repetidos são recusados, sem diferenciar maiúsculas)",
    tags=["Admin: categorias"],
    responses=RESPOSTA_409,
)
def criar_categoria(entrada: CategoriaEntrada, db: Session = Depends(obter_sessao)):
    return conversores.categoria(*categorias.criar(db, entrada.nome))


@router.put(
    "/categorias/{categoria_id}",
    response_model=CategoriaResposta,
    summary="Renomeia uma categoria",
    tags=["Admin: categorias"],
    responses={**RESPOSTA_404, **RESPOSTA_409},
)
def renomear_categoria(categoria_id: int, entrada: CategoriaEntrada, db: Session = Depends(obter_sessao)):
    return conversores.categoria(*categorias.renomear(db, categoria_id, entrada.nome))


@router.delete(
    "/categorias/{categoria_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove uma categoria (ela sai dos produtos e dos interesses dos visitantes)",
    tags=["Admin: categorias"],
    responses=RESPOSTA_404,
)
def remover_categoria(categoria_id: int, db: Session = Depends(obter_sessao)):
    categorias.remover(db, categoria_id)


@router.get("/vendedores", response_model=list[VendedorResposta], summary="Lista os vendedores", tags=["Admin: moderação"])
def listar_vendedores(
    status_vendedor: Literal["pendente", "aprovado", "suspenso"] | None = Query(default=None, alias="status"),
    db: Session = Depends(obter_sessao),
):
    return [conversores.vendedor(vendedor, quantidade) for vendedor, quantidade in moderacao.listar_vendedores(db, status_vendedor)]


def _rota_de_status(acao: str, resumo: str):
    @router.post(
        f"/vendedores/{{vendedor_id}}/{acao}",
        response_model=VendedorResposta,
        summary=resumo,
        tags=["Admin: moderação"],
        responses={**RESPOSTA_404, **RESPOSTA_409},
        name=f"{acao}_vendedor",
    )
    def mudar_status(vendedor_id: int, db: Session = Depends(obter_sessao)):
        return conversores.vendedor(*moderacao.mudar_status(db, vendedor_id, acao))


_rota_de_status("aprovar", "Aprova um vendedor pendente")
_rota_de_status("suspender", "Suspende um vendedor (os produtos somem da vitrine)")
_rota_de_status("reativar", "Reativa um vendedor suspenso")


@router.delete(
    "/vendedores/{vendedor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove o vendedor, a loja e os produtos dele",
    tags=["Admin: moderação"],
    responses=RESPOSTA_404,
)
def remover_vendedor(vendedor_id: int, db: Session = Depends(obter_sessao)):
    moderacao.remover(db, vendedor_id)
