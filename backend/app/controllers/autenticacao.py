from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.dependencies import obter_administrador, obter_sessao
from app.models import Administrador
from app.schemas.auth import AdministradorResposta, TokenResposta
from app.schemas.comum import ErroResposta
from app.services import autenticacao

router = APIRouter(prefix="/api/auth", tags=["Autenticação"])


@router.post(
    "/login",
    response_model=TokenResposta,
    summary="Faz o login do administrador",
    responses={401: {"model": ErroResposta, "description": "Usuário ou senha inválidos"}},
)
def fazer_login(formulario: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(obter_sessao)):
    token = autenticacao.fazer_login(db, formulario.username, formulario.password)
    return TokenResposta(access_token=token, token_type="bearer")


@router.get(
    "/me",
    response_model=AdministradorResposta,
    summary="Mostra o administrador logado",
    responses={401: {"model": ErroResposta, "description": "Sessão inválida ou expirada"}},
)
def ver_administrador(administrador: Administrador = Depends(obter_administrador)):
    return AdministradorResposta(usuario=administrador.usuario)
