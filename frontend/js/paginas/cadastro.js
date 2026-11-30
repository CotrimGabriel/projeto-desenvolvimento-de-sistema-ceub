import { requisitar } from "../api.js";
import { destinoSeguro, entrar, paginaInicialDo, usuarioAtual } from "../auth.js";
import { marcarCampo } from "../interface.js";
import { montarMenu } from "../menu.js";

const formulario = document.getElementById("formulario-cadastro");
const campoNome = document.getElementById("campo-nome");
const campoUsuario = document.getElementById("campo-usuario");
const campoSenha = document.getElementById("campo-senha");
const campoConfirmacao = document.getElementById("campo-confirmacao");
const campoLoja = document.getElementById("campo-loja");
const grupoLoja = document.getElementById("grupo-loja");
const erroCadastro = document.getElementById("erro-cadastro");
const botaoCadastrar = document.getElementById("botao-cadastrar");

const voltar = destinoSeguro(new URLSearchParams(location.search).get("voltar"));

function tipoEscolhido() {
    return formulario.querySelector("input[name='tipo']:checked").value;
}

function atualizarTipo() {
    const vendedor = tipoEscolhido() === "vendedor";
    grupoLoja.hidden = !vendedor;
    campoLoja.required = vendedor;
}

function validar() {
    const vendedor = tipoEscolhido() === "vendedor";
    const validacoes = [
        marcarCampo(campoNome, campoNome.value.trim().length >= 2 ? "" : "Informe o seu nome."),
        marcarCampo(
            campoUsuario,
            /^[A-Za-z0-9._-]{3,50}$/.test(campoUsuario.value.trim()) ? "" : "Use de 3 a 50 letras, números, ponto, hífen ou sublinhado."
        ),
        marcarCampo(campoSenha, campoSenha.value.length >= 6 ? "" : "A senha precisa ter pelo menos 6 caracteres."),
        marcarCampo(campoConfirmacao, campoConfirmacao.value === campoSenha.value ? "" : "As senhas não são iguais."),
        marcarCampo(campoLoja, !vendedor || campoLoja.value.trim().length >= 2 ? "" : "Informe o nome da loja."),
    ];
    const primeiroInvalido = formulario.querySelector("[aria-invalid='true']");
    if (primeiroInvalido) {
        primeiroInvalido.focus();
    }
    return validacoes.every(Boolean);
}

async function cadastrar(evento) {
    evento.preventDefault();
    erroCadastro.textContent = "";
    if (!validar()) {
        return;
    }

    const vendedor = tipoEscolhido() === "vendedor";
    const dados = { nome: campoNome.value.trim(), usuario: campoUsuario.value.trim(), senha: campoSenha.value };
    if (vendedor) {
        dados.nome_loja = campoLoja.value.trim();
    }

    botaoCadastrar.disabled = true;
    try {
        await requisitar(vendedor ? "/api/auth/cadastro/vendedor" : "/api/auth/cadastro", { metodo: "POST", corpo: dados });
        const usuario = await entrar(dados.usuario, dados.senha);
        location.replace(vendedor ? "minha-loja.html" : voltar || paginaInicialDo(usuario));
    } catch (erro) {
        erroCadastro.textContent = erro.message;
    } finally {
        botaoCadastrar.disabled = false;
    }
}

const usuarioLogado = usuarioAtual();
if (usuarioLogado) {
    location.replace(paginaInicialDo(usuarioLogado));
} else {
    montarMenu();
    formulario.querySelectorAll("input[name='tipo']").forEach((opcao) => opcao.addEventListener("change", atualizarTipo));
    formulario.addEventListener("submit", cadastrar);
    atualizarTipo();
}
