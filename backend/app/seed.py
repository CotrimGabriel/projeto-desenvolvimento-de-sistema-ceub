"""Dados iniciais. Roda na subida da aplicação e é idempotente: só cria o que falta."""

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.config import ADMIN_SENHA, ADMIN_USUARIO
from app.core.security import gerar_hash
from app.database import Base, engine
from app.models import STATUS_APROVADO, STATUS_PENDENTE, Administrador, Categoria, Cliente, Loja, Produto, Vendedor
from app.repositories import usuarios as repositorio_usuarios

# A ordem define os IDs e, por isso, a ordem inicial da vitrine (antes de qualquer clique).
CATEGORIAS = ["Eletrônicos", "Moda", "Casa", "Esporte", "Livros", "Beleza", "Brinquedos", "Games"]

CLIENTE_DEMO = ("cliente", "cliente123", "Carla Cliente")

# (usuário, senha, nome, status, nome da loja, descrição da loja, produtos)
# Cada produto: (nome, preço, emoji, descrição, [categorias])
VENDEDORES_DEMO = [
    ("vendedor", "vendedor123", "Vítor Vendedor", STATUS_APROVADO, "Mega Tech", "Eletrônicos e games com garantia.", [
        ("Fone Bluetooth", 149.90, "🎧", "Fone sem fio com 20 horas de bateria.", ["Eletrônicos"]),
        ("Mouse Gamer", 89.90, "🖱️", "Mouse com 6 botões e luz RGB.", ["Eletrônicos", "Games"]),
        ("Teclado Mecânico", 249.90, "⌨️", "Switches azuis e layout ABNT2.", ["Eletrônicos", "Games"]),
        ("Smartwatch", 399.90, "⌚", "Monitora passos, sono e batimentos.", ["Eletrônicos", "Esporte"]),
        ("Caixa de Som Portátil", 179.90, "🔊", "Resistente a respingos.", ["Eletrônicos"]),
        ("Controle sem Fio", 279.90, "🎮", "Compatível com PC e consoles.", ["Games", "Eletrônicos"]),
        ("Headset Gamer", 229.90, "🎙️", "Microfone removível e som surround.", ["Games", "Eletrônicos"]),
        ("Webcam Full HD", 199.90, "📷", "1080p com microfone embutido.", ["Eletrônicos"]),
        ("Console Portátil", 1899.90, "🕹️", "Jogue em qualquer lugar.", ["Games"]),
    ]),
    ("ana.moda", "ana123", "Ana Souza", STATUS_APROVADO, "Ateliê da Ana", "Moda e beleza para o dia a dia.", [
        ("Camiseta Básica", 49.90, "👕", "Algodão macio, várias cores.", ["Moda", "Esporte"]),
        ("Calça Jeans", 139.90, "👖", "Corte reto e lavagem escura.", ["Moda"]),
        ("Vestido Floral", 159.90, "👗", "Tecido leve, ideal para o verão.", ["Moda"]),
        ("Óculos de Sol", 119.90, "🕶️", "Proteção UV400.", ["Moda", "Beleza"]),
        ("Bolsa Tiracolo", 99.90, "👜", "Couro sintético com alça ajustável.", ["Moda"]),
        ("Batom Matte", 39.90, "💄", "Longa duração.", ["Beleza"]),
        ("Perfume Floral", 189.90, "🌸", "Fragrância suave, 100 ml.", ["Beleza"]),
        ("Kit Skincare", 129.90, "🧴", "Limpeza, tônico e hidratante.", ["Beleza"]),
        ("Kit de Esmaltes", 29.90, "💅", "Cinco cores da estação.", ["Beleza"]),
    ]),
    ("casa.cia", "casa123", "Carlos Lima", STATUS_APROVADO, "Casa & Cia", "Tudo para deixar a casa do seu jeito.", [
        ("Luminária de Mesa", 79.90, "💡", "Luz LED com três intensidades.", ["Casa", "Eletrônicos"]),
        ("Jogo de Panelas", 299.90, "🍳", "Cinco peças antiaderentes.", ["Casa"]),
        ("Cafeteira", 189.90, "☕", "Até 30 xícaras.", ["Casa", "Eletrônicos"]),
        ("Vaso de Planta", 44.90, "🪴", "Cerâmica com prato.", ["Casa"]),
        ("Jogo de Cama Casal", 219.90, "🛏️", "Quatro peças, 200 fios.", ["Casa"]),
        ("Relógio de Parede", 69.90, "🕰️", "Ponteiros silenciosos.", ["Casa"]),
        ("Jogo de Toalhas", 129.90, "🛁", "Quatro peças felpudas.", ["Casa", "Beleza"]),
        ("Liquidificador", 159.90, "🥤", "Dez velocidades.", ["Casa", "Eletrônicos"]),
    ]),
    ("esporte.total", "esporte123", "Bruno Alves", STATUS_APROVADO, "Esporte Total", "Equipamentos para todas as idades.", [
        ("Tênis de Corrida", 299.90, "👟", "Amortecimento leve.", ["Esporte", "Moda"]),
        ("Bola de Futebol", 89.90, "⚽", "Tamanho oficial.", ["Esporte", "Brinquedos"]),
        ("Garrafa Térmica", 59.90, "🍶", "Mantém gelado por 12 horas.", ["Esporte", "Casa"]),
        ("Tapete de Yoga", 99.90, "🧘", "Antiderrapante, 6 mm.", ["Esporte"]),
        ("Bicicleta Infantil", 499.90, "🚲", "Aro 16 com rodinhas.", ["Esporte", "Brinquedos"]),
        ("Patinete", 249.90, "🛴", "Dobrável e com freio.", ["Brinquedos", "Esporte"]),
        ("Boné Esportivo", 59.90, "🧢", "Tecido respirável.", ["Esporte", "Moda"]),
        ("Halteres (par de 5 kg)", 119.90, "🏋️", "Revestidos de borracha.", ["Esporte"]),
    ]),
    ("letras", "letras123", "Lúcia Martins", STATUS_APROVADO, "Letras & Jogos", "Livros, jogos e brinquedos.", [
        ("Livro de Ficção Científica", 59.90, "📘", "Edição de bolso.", ["Livros"]),
        ("Livro de Receitas", 79.90, "📕", "100 receitas do dia a dia.", ["Livros", "Casa"]),
        ("HQ Edição Especial", 49.90, "📚", "Capa dura.", ["Livros"]),
        ("Box de Fantasia", 199.90, "📖", "Trilogia completa.", ["Livros"]),
        ("Quebra-Cabeça 1000 Peças", 69.90, "🧩", "Paisagem de montanha.", ["Brinquedos"]),
        ("Jogo de Tabuleiro", 149.90, "🎲", "De 2 a 6 jogadores.", ["Brinquedos", "Games"]),
        ("Ursinho de Pelúcia", 79.90, "🧸", "Antialérgico, 40 cm.", ["Brinquedos"]),
        ("Blocos de Montar", 189.90, "🧱", "500 peças coloridas.", ["Brinquedos"]),
        ("Guia de Videogames Retrô", 89.90, "👾", "A história dos clássicos.", ["Livros", "Games"]),
        ("Caderno de Desenho", 34.90, "✏️", "Papel 150 g, 96 folhas.", ["Livros"]),
    ]),
    # Vendedor pendente: serve para testar a moderação. Os produtos dele não aparecem na vitrine.
    ("novo.vendedor", "novo123", "Nina Rocha", STATUS_PENDENTE, "Empório Novo", "Cestas e presentes.", [
        ("Cesta de Café da Manhã", 149.90, "🧺", "Pães, geleias e frutas.", ["Casa"]),
        ("Kit Churrasco", 129.90, "🍖", "Tábua, faca e garfo.", ["Casa"]),
    ]),
]


def criar_administrador_inicial(db: Session):
    if repositorio_usuarios.existe_administrador(db):
        return
    db.add(Administrador(usuario=ADMIN_USUARIO.lower(), nome="Administrador", senha_hash=gerar_hash(ADMIN_SENHA)))
    db.flush()


def popular_demonstracao(db: Session):
    if db.scalars(select(Categoria.id).limit(1)).first() is not None:
        return

    categorias = {nome: Categoria(nome=nome) for nome in CATEGORIAS}
    db.add_all(categorias.values())
    db.flush()

    usuario, senha, nome = CLIENTE_DEMO
    if repositorio_usuarios.buscar_por_login(db, usuario) is None:
        db.add(Cliente(usuario=usuario, nome=nome, senha_hash=gerar_hash(senha)))

    for usuario, senha, nome, status, nome_loja, descricao, produtos in VENDEDORES_DEMO:
        if repositorio_usuarios.buscar_por_login(db, usuario) is not None:
            continue
        vendedor = Vendedor(usuario=usuario, nome=nome, senha_hash=gerar_hash(senha), status_vendedor=status)
        vendedor.loja = Loja(nome=nome_loja, descricao=descricao)
        db.add(vendedor)
        db.flush()
        for nome_produto, preco, emoji, descricao_produto, tags in produtos:
            db.add(
                Produto(
                    loja_id=vendedor.loja.id,
                    nome=nome_produto,
                    preco=preco,
                    imagem=emoji,
                    descricao=descricao_produto,
                    categorias=[categorias[tag] for tag in tags],
                )
            )
    db.flush()


def preparar_banco():
    """Cria as tabelas e os dados iniciais. O advisory lock evita corrida entre processos."""
    with engine.begin() as conexao:
        conexao.execute(text("SELECT pg_advisory_xact_lock(1)"))
        Base.metadata.create_all(conexao)
        with Session(bind=conexao) as db:
            criar_administrador_inicial(db)
            popular_demonstracao(db)
