from fastapi import Cookie, Depends, Response
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import UM_ANO_EM_SEGUNDOS
from app.database import SessaoLocal
from app.models import Administrador, Visitante
from app.services import autenticacao, visitantes

esquema_oauth = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def obter_sessao():
    with SessaoLocal() as db:
        yield db


def obter_visitante(
    response: Response,
    visitante_id: str | None = Cookie(default=None),
    db: Session = Depends(obter_sessao),
) -> Visitante:
    visitante, criado = visitantes.obter_ou_criar(db, visitante_id)
    if criado:
        response.set_cookie(
            key="visitante_id",
            value=visitante.id,
            max_age=UM_ANO_EM_SEGUNDOS,
            httponly=True,
            samesite="lax",
        )
    return visitante


def obter_administrador(token: str = Depends(esquema_oauth), db: Session = Depends(obter_sessao)) -> Administrador:
    return autenticacao.usuario_do_token(db, token)
