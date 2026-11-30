from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import PASTA_FRONTEND
from app.controllers import autenticacao, eventos, produtos
from app.core.excecoes import AcessoNegado, Conflito, DadosInvalidos, ErroNegocio, NaoAutenticado, NaoEncontrado
from app.seed import preparar_banco

CODIGOS_HTTP = {
    NaoEncontrado: status.HTTP_404_NOT_FOUND,
    Conflito: status.HTTP_409_CONFLICT,
    DadosInvalidos: status.HTTP_400_BAD_REQUEST,
    NaoAutenticado: status.HTTP_401_UNAUTHORIZED,
    AcessoNegado: status.HTTP_403_FORBIDDEN,
}


@asynccontextmanager
async def ciclo_de_vida(app):
    preparar_banco()
    yield


app = FastAPI(
    title="API de Taggeamento Web",
    description="Protótipo de e-commerce que ordena os produtos conforme as categorias clicadas por cada visitante.",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)


@app.exception_handler(ErroNegocio)
async def tratar_erro_de_negocio(request: Request, erro: ErroNegocio):
    """Único ponto que traduz os erros de negócio em respostas HTTP."""
    codigo = CODIGOS_HTTP.get(type(erro), status.HTTP_400_BAD_REQUEST)
    cabecalhos = {"WWW-Authenticate": "Bearer"} if codigo == status.HTTP_401_UNAUTHORIZED else None
    return JSONResponse(status_code=codigo, content={"detail": erro.mensagem}, headers=cabecalhos)


@app.exception_handler(Exception)
async def tratar_erro_inesperado(request: Request, erro: Exception):
    return JSONResponse(status_code=500, content={"detail": "Erro interno no servidor"})


for modulo in (autenticacao, produtos, eventos):
    app.include_router(modulo.router)

app.mount("/", StaticFiles(directory=PASTA_FRONTEND, html=True), name="frontend")
