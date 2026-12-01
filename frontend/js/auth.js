import { apagarToken, lerToken, requisitar, salvarToken } from "./api.js";
import { mostrarAcessoNegado } from "./interface.js";

const CHAVE_USUARIO = "loja_usuario";

const HERANCA = {
    cliente: ["cliente"],
    vendedor: ["vendedor", "cliente"],
    administrador: ["administrador"],
};

export function temPapel(usuario, papel) {
    return Boolean(usuario) && (HERANCA[usuario.papel] || []).includes(papel);
}

function salvarUsuario(usuario) {
    try {
        sessionStorage.setItem(CHAVE_USUARIO, JSON.stringify(usuario));
    } catch (erro) {
    }
}

export function usuarioAtual() {
    if (!lerToken()) {
        return null;
    }
    try {
        return JSON.parse(sessionStorage.getItem(CHAVE_USUARIO));
    } catch (erro) {
        return null;
    }
}

export async function entrar(usuario, senha) {
    const resposta = await requisitar("/api/auth/login", {
        metodo: "POST",
        formulario: { username: usuario, password: senha },
    });
    salvarToken(resposta.access_token);
    salvarUsuario(resposta.usuario);
    window.dispatchEvent(new Event("sessao-alterada"));
    return resposta.usuario;
}

export function sair() {
    apagarToken();
    try {
        sessionStorage.removeItem(CHAVE_USUARIO);
    } catch (erro) {
    }
    window.dispatchEvent(new Event("sessao-alterada"));
}

export async function atualizarUsuario() {
    if (!lerToken()) {
        return null;
    }
    try {
        const usuario = await requisitar("/api/auth/me");
        salvarUsuario(usuario);
        return usuario;
    } catch (erro) {
        if (erro.status === 401) {
            sair();
            return null;
        }
        throw erro;
    }
}

export function linkDeLogin(destino) {
    return `login.html?voltar=${encodeURIComponent(destino)}`;
}

export function destinoSeguro(destino) {
    return /^[a-z-]+\.html$/.test(destino || "") ? destino : null;
}

export function paginaInicialDo(usuario) {
    return temPapel(usuario, "administrador") ? "admin.html" : "index.html";
}

export async function protegerPagina(papel) {
    const paginaAtual = location.pathname.split("/").pop() || "index.html";
    let usuario = null;
    try {
        usuario = await atualizarUsuario();
    } catch (erro) {
        mostrarAcessoNegado("Não foi possível falar com o servidor. Tente novamente.");
        return null;
    }
    if (!usuario) {
        location.replace(linkDeLogin(paginaAtual));
        return null;
    }
    if (!temPapel(usuario, papel)) {
        mostrarAcessoNegado("Esta página não está disponível para o seu perfil.");
        return null;
    }
    return usuario;
}
