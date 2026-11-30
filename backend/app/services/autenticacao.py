from sqlalchemy.orm import Session

from app.core import security
from app.core.excecoes import NaoAutenticado
from app.models import Administrador
from app.repositories import usuarios as repositorio

MENSAGEM_LOGIN_INVALIDO = "Usuário ou senha inválidos"


def fazer_login(db: Session, usuario: str, senha: str) -> str:
    administrador = repositorio.buscar_administrador(db, usuario)
    hash_salvo = administrador.senha_hash if administrador else security.HASH_FALSO
    if not security.senha_confere(senha, hash_salvo) or administrador is None:
        raise NaoAutenticado(MENSAGEM_LOGIN_INVALIDO)
    return security.criar_token({"sub": administrador.usuario})


def usuario_do_token(db: Session, token: str) -> Administrador:
    dados = security.ler_token(token)
    administrador = repositorio.buscar_administrador(db, dados.get("sub")) if dados else None
    if administrador is None:
        raise NaoAutenticado("Sessão inválida ou expirada")
    return administrador
