class ErroNegocio(Exception):
    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem


class NaoEncontrado(ErroNegocio):
    pass


class Conflito(ErroNegocio):
    pass


class DadosInvalidos(ErroNegocio):
    pass


class NaoAutenticado(ErroNegocio):
    pass


class AcessoNegado(ErroNegocio):
    pass
