// Acesso à API: guarda o token JWT e faz o fetch com o cabeçalho Authorization.

const CHAVE_TOKEN = "loja_token";

export class ErroApi extends Error {
    constructor(mensagem, status) {
        super(mensagem);
        this.status = status;
    }
}

export function lerToken() {
    try {
        return sessionStorage.getItem(CHAVE_TOKEN);
    } catch (erro) {
        return null;
    }
}

export function salvarToken(token) {
    try {
        sessionStorage.setItem(CHAVE_TOKEN, token);
    } catch (erro) {
        throw new ErroApi("Não foi possível manter a sessão neste navegador.", 0);
    }
}

export function apagarToken() {
    try {
        sessionStorage.removeItem(CHAVE_TOKEN);
    } catch (erro) {
        // Sem acesso ao sessionStorage não há token para apagar.
    }
}

const MENSAGENS_PADRAO = {
    401: "Sua sessão expirou. Entre novamente.",
    403: "Você não tem permissão para fazer isso.",
    404: "Registro não encontrado.",
    422: "Confira os dados informados.",
};

function lerMensagemDeErro(corpo, status) {
    if (typeof corpo.detail === "string") {
        return corpo.detail;
    }
    if (Array.isArray(corpo.detail) && corpo.detail.length > 0) {
        const campo = corpo.detail[0].loc ? corpo.detail[0].loc.at(-1) : "";
        return campo ? `Confira o campo "${campo}".` : MENSAGENS_PADRAO[422];
    }
    return MENSAGENS_PADRAO[status] || "Erro ao falar com o servidor.";
}

export async function requisitar(url, { metodo = "GET", corpo, formulario } = {}) {
    const cabecalhos = {};
    const token = lerToken();
    if (token) {
        cabecalhos.Authorization = `Bearer ${token}`;
    }

    let dados;
    if (corpo !== undefined) {
        cabecalhos["Content-Type"] = "application/json";
        dados = JSON.stringify(corpo);
    } else if (formulario !== undefined) {
        cabecalhos["Content-Type"] = "application/x-www-form-urlencoded";
        dados = new URLSearchParams(formulario);
    }

    let resposta;
    try {
        resposta = await fetch(url, { method: metodo, headers: cabecalhos, body: dados });
    } catch (erro) {
        throw new ErroApi("Erro ao falar com o servidor.", 0);
    }

    if (!resposta.ok) {
        const corpoErro = await resposta.json().catch(() => ({}));
        if (resposta.status === 401 && token) {
            apagarToken();
            window.dispatchEvent(new Event("sessao-alterada"));
        }
        throw new ErroApi(lerMensagemDeErro(corpoErro, resposta.status), resposta.status);
    }
    return resposta.status === 204 ? null : resposta.json();
}
