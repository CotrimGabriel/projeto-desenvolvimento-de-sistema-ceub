"""Cadastro, login, sessão e regras de papel."""

from sqlalchemy.orm import Session

from app.core import security
from app.core.excecoes import AcessoNegado, Conflito, NaoAutenticado
from app.models import PAPEIS, STATUS_PENDENTE, STATUS_SUSPENSO, Cliente, Loja, Usuario, Vendedor
from app.repositories import usuarios as repositorio

MENSAGEM_LOGIN_INVALIDO = "Usuário ou senha inválidos"
MENSAGEM_SESSAO_INVALIDA = "Sessão inválida ou expirada"
MENSAGENS_STATUS_VENDEDOR = {
    STATUS_PENDENTE: "Sua loja está aguardando a aprovação de um administrador.",
    STATUS_SUSPENSO: "Sua loja está suspensa. Fale com um administrador para reativá-la.",
}


def fazer_login(db: Session, usuario: str, senha: str) -> tuple[str, Usuario]:
    conta = repositorio.buscar_por_login(db, usuario.strip())
    # Sem a conta, compara com um hash falso: a resposta leva o mesmo tempo e não revela quem existe.
    hash_salvo = conta.senha_hash if conta else security.HASH_FALSO
    if not security.senha_confere(senha, hash_salvo) or conta is None:
        raise NaoAutenticado(MENSAGEM_LOGIN_INVALIDO)
    return security.criar_token({"sub": str(conta.id), "papel": conta.papel}), conta


def usuario_do_token(db: Session, token: str) -> Usuario:
    dados = security.ler_token(token) or {}
    conta = repositorio.buscar_por_id(db, int(dados["sub"])) if str(dados.get("sub", "")).isdigit() else None
    # O papel do token precisa bater com o do banco (ex.: vendedor removido perde a sessão).
    if conta is None or conta.papel != dados.get("papel"):
        raise NaoAutenticado(MENSAGEM_SESSAO_INVALIDA)
    return conta


def _criar_conta(db: Session, conta: Cliente, senha: str) -> Cliente:
    """Parte comum dos cadastros. O vendedor reaproveita tudo o que o cliente usa."""
    if repositorio.buscar_por_login(db, conta.usuario) is not None:
        raise Conflito("Este nome de usuário já está em uso")
    conta.usuario = conta.usuario.lower()
    conta.senha_hash = security.gerar_hash(senha)
    return repositorio.adicionar(db, conta)


def cadastrar_cliente(db: Session, nome: str, usuario: str, senha: str) -> Cliente:
    conta = _criar_conta(db, Cliente(nome=nome, usuario=usuario), senha)
    db.commit()
    return conta


def cadastrar_vendedor(db: Session, nome: str, usuario: str, senha: str, nome_loja: str) -> Vendedor:
    vendedor = Vendedor(nome=nome, usuario=usuario, status_vendedor=STATUS_PENDENTE)
    vendedor.loja = Loja(nome=nome_loja, descricao="")
    _criar_conta(db, vendedor, senha)
    db.commit()
    return vendedor


def tem_papel(conta: Usuario, papeis: tuple[str, ...]) -> bool:
    """Usa isinstance: como Vendedor herda de Cliente, quem exige "cliente" também aceita o vendedor."""
    return isinstance(conta, tuple(PAPEIS[papel] for papel in papeis))


def verificar_papel(conta: Usuario, papeis: tuple[str, ...]):
    if not tem_papel(conta, papeis):
        raise AcessoNegado("Você não tem permissão para acessar este recurso")


def verificar_vendedor_aprovado(conta: Usuario) -> Vendedor:
    verificar_papel(conta, ("vendedor",))
    if not conta.aprovado:
        raise AcessoNegado(MENSAGENS_STATUS_VENDEDOR.get(conta.status_vendedor, "Sua loja não está ativa."))
    return conta
