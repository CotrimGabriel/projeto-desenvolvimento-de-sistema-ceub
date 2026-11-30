from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.controllers import conversores
from app.core.dependencies import obter_sessao, usuario_logado
from app.models import Usuario
from app.schemas.auth import CadastroClienteEntrada, CadastroVendedorEntrada, TokenResposta, UsuarioResposta
from app.schemas.comum import RESPOSTA_401, RESPOSTA_409, ErroResposta
from app.services import autenticacao

router = APIRouter(prefix="/api/auth", tags=["Autenticação"])


@router.post(
    "/login",
    response_model=TokenResposta,
    summary="Faz o login (cliente, vendedor ou administrador) e devolve o token JWT",
    responses={401: {"model": ErroResposta, "description": "Usuário ou senha inválidos"}},
)
def fazer_login(formulario: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(obter_sessao)):
    token, conta = autenticacao.fazer_login(db, formulario.username, formulario.password)
    return TokenResposta(access_token=token, token_type="bearer", usuario=conversores.usuario(conta))


@router.post(
    "/cadastro",
    response_model=UsuarioResposta,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastra um cliente",
    responses=RESPOSTA_409,
)
def cadastrar_cliente(entrada: CadastroClienteEntrada, db: Session = Depends(obter_sessao)):
    conta = autenticacao.cadastrar_cliente(db, entrada.nome, entrada.usuario, entrada.senha)
    return conversores.usuario(conta)


@router.post(
    "/cadastro/vendedor",
    response_model=UsuarioResposta,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastra um vendedor (fica pendente até um administrador aprovar)",
    responses=RESPOSTA_409,
)
def cadastrar_vendedor(entrada: CadastroVendedorEntrada, db: Session = Depends(obter_sessao)):
    conta = autenticacao.cadastrar_vendedor(db, entrada.nome, entrada.usuario, entrada.senha, entrada.nome_loja)
    return conversores.usuario(conta)


@router.get("/me", response_model=UsuarioResposta, summary="Mostra o usuário logado", responses=RESPOSTA_401)
def ver_usuario(conta: Usuario = Depends(usuario_logado)):
    return conversores.usuario(conta)
