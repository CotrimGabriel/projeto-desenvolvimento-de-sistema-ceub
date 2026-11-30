import uuid
from datetime import datetime, timezone

import bcrypt
import jwt

from app.config import DURACAO_TOKEN, JWT_ALGORITMO, JWT_SEGREDO


def gerar_hash(senha: str) -> str:
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def senha_confere(senha: str, senha_hash: str) -> bool:
    return bcrypt.checkpw(senha.encode(), senha_hash.encode())


# Usado quando o usuário não existe, para o login levar o mesmo tempo nos dois casos.
HASH_FALSO = gerar_hash(str(uuid.uuid4()))


def criar_token(dados: dict) -> str:
    expira_em = datetime.now(timezone.utc) + DURACAO_TOKEN
    return jwt.encode({**dados, "exp": expira_em}, JWT_SEGREDO, algorithm=JWT_ALGORITMO)


def ler_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, JWT_SEGREDO, algorithms=[JWT_ALGORITMO])
    except jwt.InvalidTokenError:
        return None
