"""Gera visitantes e cliques fictícios para testes e demonstração.

Uso, com o projeto rodando (docker compose up):

    docker compose exec app python dados_ficticios.py

Os produtos, as lojas e os usuários de demonstração já vêm do seed (app/seed.py).
Este script só acrescenta visitantes anônimos com cliques espalhados pelos
últimos 90 dias e dois administradores extras. Pode ser rodado várias vezes:
os visitantes fictícios são recriados do zero a cada execução.
"""

import random
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select

from app.core.security import gerar_hash
from app.database import SessaoLocal
from app.models import Administrador, Categoria, Interesse, Usuario, Visitante
from app.seed import preparar_banco

SEMENTE = 2026
QUANTIDADE_VISITANTES = 60
PREFIXO_VISITANTE = "f1c71c10"  # marca os IDs fictícios para poder apagá-los depois

# Perfis de comportamento: peso de cada categoria nos cliques do visitante.
PERFIS = [
    {"Eletrônicos": 8, "Games": 6, "Moda": 1},  # fã de tecnologia
    {"Moda": 8, "Beleza": 5, "Esporte": 1},  # fã de moda
    {"Casa": 8, "Livros": 2, "Eletrônicos": 1},  # fã de casa
    {"Esporte": 6, "Brinquedos": 4, "Moda": 2},  # família esportiva
    {"Livros": 5, "Games": 3, "Brinquedos": 3},  # leitor e jogador
]

ADMINISTRADORES_EXTRAS = [
    ("maria.gerente", "maria123", "Maria Gerente"),
    ("joao.estoque", "joao123", "João Estoque"),
]


def id_ficticio(gerador: random.Random) -> str:
    return PREFIXO_VISITANTE + str(uuid.UUID(int=gerador.getrandbits(128)))[8:]


def apagar_visitantes_ficticios(db):
    filtro = f"{PREFIXO_VISITANTE}%"
    db.execute(delete(Interesse).where(Interesse.visitante_id.like(filtro)))
    db.execute(delete(Visitante).where(Visitante.id.like(filtro)))


def criar_visitantes(db, gerador: random.Random) -> int:
    categorias = {categoria.nome: categoria for categoria in db.scalars(select(Categoria))}
    agora = datetime.now(timezone.utc)
    total_cliques = 0

    for _ in range(QUANTIDADE_VISITANTES):
        criado_em = agora - timedelta(days=gerador.randint(1, 90), minutes=gerador.randint(0, 1439))
        visitante = Visitante(id=id_ficticio(gerador), criado_em=criado_em)
        db.add(visitante)
        db.flush()  # grava o visitante antes dos interesses (chave estrangeira)

        # Ignora categorias que o administrador tenha removido ou renomeado.
        perfil = {nome: peso for nome, peso in gerador.choice(PERFIS).items() if nome in categorias}
        if not perfil:
            continue
        cliques_do_visitante = gerador.randint(0, 25)  # alguns visitantes só olham e não clicam
        escolhas = gerador.choices(list(perfil), weights=list(perfil.values()), k=cliques_do_visitante)

        for nome_categoria in set(escolhas):
            segundos_desde_criacao = int((agora - criado_em).total_seconds())
            db.add(
                Interesse(
                    visitante_id=visitante.id,
                    categoria_id=categorias[nome_categoria].id,
                    cliques=escolhas.count(nome_categoria),
                    ultimo_clique=criado_em + timedelta(seconds=gerador.randint(0, segundos_desde_criacao)),
                )
            )
        total_cliques += cliques_do_visitante

    return total_cliques


def adicionar_administradores(db) -> int:
    novos = 0
    for usuario, senha, nome in ADMINISTRADORES_EXTRAS:
        if db.scalars(select(Usuario).where(Usuario.usuario == usuario)).first() is None:
            db.add(Administrador(usuario=usuario, nome=nome, senha_hash=gerar_hash(senha)))
            novos += 1
    return novos


def main():
    preparar_banco()  # garante tabelas e dados de demonstração
    gerador = random.Random(SEMENTE)

    with SessaoLocal() as db:
        apagar_visitantes_ficticios(db)
        cliques = criar_visitantes(db, gerador)
        administradores = adicionar_administradores(db)
        db.commit()

        print("Dados fictícios prontos:")
        print(f"  visitantes fictícios .. {QUANTIDADE_VISITANTES}")
        print(f"  cliques simulados ..... {cliques}")
        print(f"  administradores novos . {administradores}")


if __name__ == "__main__":
    main()
