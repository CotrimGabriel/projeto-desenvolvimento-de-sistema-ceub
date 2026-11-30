import { destinoSeguro, entrar, paginaInicialDo, usuarioAtual } from "../auth.js";
import { montarMenu } from "../menu.js";

const formulario = document.getElementById("formulario-login");
const campoUsuario = document.getElementById("campo-usuario");
const campoSenha = document.getElementById("campo-senha");
const erroLogin = document.getElementById("erro-login");
const botaoEntrar = document.getElementById("botao-entrar");
const motivo = document.getElementById("motivo-login");
const linkCadastro = document.getElementById("link-cadastro");

const voltar = destinoSeguro(new URLSearchParams(location.search).get("voltar"));

function irParaDestino(usuario) {
    location.replace(voltar || paginaInicialDo(usuario));
}

async function fazerLogin(evento) {
    evento.preventDefault();
    erroLogin.textContent = "";

    const usuario = campoUsuario.value.trim();
    const senha = campoSenha.value;
    if (!usuario || !senha) {
        erroLogin.textContent = "Preencha o usuário e a senha.";
        (usuario ? campoSenha : campoUsuario).focus();
        return;
    }

    botaoEntrar.disabled = true;
    try {
        irParaDestino(await entrar(usuario, senha));
    } catch (erro) {
        erroLogin.textContent = erro.message;
        campoSenha.value = "";
        campoSenha.focus();
    } finally {
        botaoEntrar.disabled = false;
    }
}

const usuarioLogado = usuarioAtual();
if (usuarioLogado) {
    irParaDestino(usuarioLogado);
} else {
    montarMenu();
    if (voltar === "checkout.html") {
        motivo.textContent = "Para finalizar a compra, entre ou cadastre-se como cliente.";
        motivo.hidden = false;
    }
    if (voltar) {
        linkCadastro.href = `cadastro.html?voltar=${encodeURIComponent(voltar)}`;
    }
    formulario.addEventListener("submit", fazerLogin);
    campoUsuario.focus();
}
