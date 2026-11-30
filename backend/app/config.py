import os
from datetime import timedelta
from pathlib import Path

DATABASE_URL = os.environ["DATABASE_URL"]
JWT_SEGREDO = os.environ["JWT_SEGREDO"]
JWT_ALGORITMO = "HS256"
DURACAO_TOKEN = timedelta(hours=2)
ADMIN_USUARIO = os.environ.get("ADMIN_USUARIO", "admin")
ADMIN_SENHA = os.environ["ADMIN_SENHA"]

PASTA_FRONTEND = Path(os.environ.get("PASTA_FRONTEND", Path(__file__).resolve().parents[2] / "frontend"))
UM_ANO_EM_SEGUNDOS = 60 * 60 * 24 * 365
