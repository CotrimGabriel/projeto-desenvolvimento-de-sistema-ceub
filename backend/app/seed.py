from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.config import ADMIN_SENHA, ADMIN_USUARIO
from app.core.security import gerar_hash
from app.database import Base, engine
from app.models import Administrador, Categoria, Produto
from app.repositories import usuarios as repositorio_usuarios

CATALOGO = {
    "Eletrônicos": [("Fone Bluetooth", 149.90, "🎧"), ("Mouse Gamer", 89.90, "🖱️"), ("Teclado Mecânico", 249.90, "⌨️")],
    "Moda": [("Camiseta Básica", 49.90, "👕"), ("Calça Jeans", 139.90, "👖"), ("Tênis Casual", 229.90, "👟")],
    "Casa": [("Luminária de Mesa", 79.90, "💡"), ("Jogo de Panelas", 299.90, "🍳"), ("Cafeteira", 189.90, "☕")],
}


def criar_administrador_inicial(db: Session):
    if repositorio_usuarios.existe_administrador(db):
        return
    db.add(Administrador(usuario=ADMIN_USUARIO, senha_hash=gerar_hash(ADMIN_SENHA)))
    db.flush()


def popular_catalogo(db: Session):
    if db.scalars(select(Categoria.id).limit(1)).first() is not None:
        return
    for nome_categoria, itens in CATALOGO.items():
        categoria = Categoria(nome=nome_categoria)
        db.add(categoria)
        db.flush()
        for nome, preco, emoji in itens:
            db.add(Produto(nome=nome, preco=preco, emoji=emoji, categoria_id=categoria.id))
    db.flush()


def preparar_banco():
    """Cria as tabelas e os dados iniciais. O advisory lock evita corrida entre processos."""
    with engine.begin() as conexao:
        conexao.execute(text("SELECT pg_advisory_xact_lock(1)"))
        Base.metadata.create_all(conexao)
        with Session(bind=conexao) as db:
            popular_catalogo(db)
            criar_administrador_inicial(db)
