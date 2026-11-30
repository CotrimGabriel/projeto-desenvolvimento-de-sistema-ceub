// Minha loja: só para vendedor aprovado. Pendente ou suspenso vê uma explicação.

import { requisitar } from "../api.js";
import { protegerPagina } from "../auth.js";
import { criarBotao, criarElemento, criarImagemProduto, criarTags, ehUrl, formatoMoeda, marcarCampo, mostrarAviso } from "../interface.js";
import { montarMenu } from "../menu.js";

const SITUACOES = {
    pendente: ["Loja aguardando aprovação", "Seu cadastro de vendedor foi recebido. Assim que um administrador aprovar, você poderá cadastrar produtos. Enquanto isso, você pode comprar normalmente."],
    suspenso: ["Loja suspensa", "Sua loja foi suspensa por um administrador e os seus produtos não aparecem na vitrine. Fale com a administração para reativá-la. Você continua podendo comprar."],
};

const formularioLoja = document.getElementById("formulario-loja");
const campoNomeLoja = document.getElementById("campo-nome-loja");
const campoDescricaoLoja = document.getElementById("campo-descricao-loja");

const formularioProduto = document.getElementById("formulario-produto");
const tituloFormulario = document.getElementById("titulo-formulario-produto");
const campoNome = document.getElementById("campo-nome-produto");
const campoPreco = document.getElementById("campo-preco");
const campoImagem = document.getElementById("campo-imagem");
const campoDescricao = document.getElementById("campo-descricao-produto");
const listaCategorias = document.getElementById("lista-categorias");
const erroProduto = document.getElementById("erro-produto");
const botaoNovo = document.getElementById("botao-novo-produto");
const listaProdutos = document.getElementById("lista-produtos");

let produtoEmEdicao = null;

function mostrarSituacao(status) {
    const [titulo, texto] = SITUACOES[status] || ["Loja indisponível", "Sua loja não está ativa no momento."];
    document.getElementById("titulo-situacao").textContent = titulo;
    document.getElementById("texto-situacao").textContent = texto;
    document.getElementById("situacao-loja").hidden = false;
}

async function carregarLoja() {
    const loja = await requisitar("/api/minha-loja");
    campoNomeLoja.value = loja.nome;
    campoDescricaoLoja.value = loja.descricao;
}

async function salvarLoja(evento) {
    evento.preventDefault();
    if (!marcarCampo(campoNomeLoja, campoNomeLoja.value.trim().length >= 2 ? "" : "Informe o nome da loja.")) {
        campoNomeLoja.focus();
        return;
    }
    try {
        await requisitar("/api/minha-loja", {
            metodo: "PUT",
            corpo: { nome: campoNomeLoja.value.trim(), descricao: campoDescricaoLoja.value.trim() },
        });
        mostrarAviso("Dados da loja salvos.");
    } catch (erro) {
        mostrarAviso(erro.message);
    }
}

async function carregarCategorias() {
    const categorias = await requisitar("/api/categorias");
    listaCategorias.replaceChildren();
    categorias.forEach((categoria) => {
        const rotulo = criarElemento("label", "");
        const caixa = document.createElement("input");
        caixa.type = "checkbox";
        caixa.value = categoria.id;
        rotulo.append(caixa, ` ${categoria.nome}`);
        listaCategorias.appendChild(rotulo);
    });
}

function criarLinhaProduto(produto) {
    const linha = criarElemento("li", "item-gestao");
    const dados = criarElemento("div", "item-gestao-dados");
    dados.append(
        criarElemento("strong", "", produto.nome),
        criarElemento("span", "card-preco", formatoMoeda.format(produto.preco)),
        criarTags(produto.categorias)
    );
    const acoes = criarElemento("div", "item-gestao-acoes");
    acoes.append(
        criarBotao("Editar", "botao-secundario", () => abrirFormulario(produto), `Editar ${produto.nome}`),
        criarBotao("Remover", "botao-perigo", () => removerProduto(produto), `Remover ${produto.nome}`)
    );
    linha.append(criarImagemProduto(produto.imagem, produto.nome, "item-imagem"), dados, acoes);
    return linha;
}

async function carregarProdutos() {
    const produtos = await requisitar("/api/minha-loja/produtos");
    listaProdutos.replaceChildren();
    if (produtos.length === 0) {
        listaProdutos.appendChild(criarElemento("li", "vazio", "Você ainda não tem produtos. Clique em \"Novo produto\"."));
        return;
    }
    produtos.forEach((produto) => listaProdutos.appendChild(criarLinhaProduto(produto)));
}

function abrirFormulario(produto) {
    produtoEmEdicao = produto || null;
    tituloFormulario.textContent = produto ? `Editar ${produto.nome}` : "Novo produto";
    campoNome.value = produto ? produto.nome : "";
    campoPreco.value = produto ? produto.preco : "";
    campoImagem.value = produto ? produto.imagem : "";
    campoDescricao.value = produto ? produto.descricao : "";
    const marcadas = new Set(produto ? produto.categorias.map((categoria) => String(categoria.id)) : []);
    listaCategorias.querySelectorAll("input").forEach((caixa) => {
        caixa.checked = marcadas.has(caixa.value);
    });
    [campoNome, campoPreco, campoImagem].forEach((campo) => marcarCampo(campo, ""));
    erroProduto.textContent = "";
    formularioProduto.hidden = false;
    campoNome.focus();
}

function fecharFormulario() {
    formularioProduto.hidden = true;
    produtoEmEdicao = null;
    botaoNovo.focus();
}

function validarProduto() {
    const preco = Number(campoPreco.value);
    const imagem = campoImagem.value.trim();
    const validacoes = [
        marcarCampo(campoNome, campoNome.value.trim().length >= 2 ? "" : "Informe o nome do produto."),
        marcarCampo(campoPreco, preco > 0 && preco <= 1000000 ? "" : "Informe um preço maior que zero."),
        marcarCampo(campoImagem, imagem && (ehUrl(imagem) || imagem.length <= 16) ? "" : "Use um emoji ou uma URL que comece com http:// ou https://."),
    ];
    const primeiroInvalido = formularioProduto.querySelector("[aria-invalid='true']");
    if (primeiroInvalido) {
        primeiroInvalido.focus();
    }
    return validacoes.every(Boolean);
}

async function salvarProduto(evento) {
    evento.preventDefault();
    erroProduto.textContent = "";
    if (!validarProduto()) {
        return;
    }
    const corpo = {
        nome: campoNome.value.trim(),
        preco: Number(campoPreco.value),
        imagem: campoImagem.value.trim(),
        descricao: campoDescricao.value.trim(),
        categoria_ids: [...listaCategorias.querySelectorAll("input:checked")].map((caixa) => Number(caixa.value)),
    };
    try {
        if (produtoEmEdicao) {
            await requisitar(`/api/minha-loja/produtos/${produtoEmEdicao.id}`, { metodo: "PUT", corpo });
            mostrarAviso("Produto atualizado.");
        } else {
            await requisitar("/api/minha-loja/produtos", { metodo: "POST", corpo });
            mostrarAviso("Produto criado. Ele já aparece na vitrine.");
        }
        fecharFormulario();
        await carregarProdutos();
    } catch (erro) {
        erroProduto.textContent = erro.message;
    }
}

async function removerProduto(produto) {
    if (!confirm(`Remover o produto "${produto.nome}"? Ele sai da vitrine.`)) {
        return;
    }
    try {
        await requisitar(`/api/minha-loja/produtos/${produto.id}`, { metodo: "DELETE" });
        mostrarAviso("Produto removido.");
        await carregarProdutos();
    } catch (erro) {
        mostrarAviso(erro.message);
    }
}

async function iniciar() {
    montarMenu();
    const usuario = await protegerPagina("vendedor");
    if (!usuario) {
        return;
    }
    if (usuario.status_vendedor !== "aprovado") {
        mostrarSituacao(usuario.status_vendedor);
        return;
    }
    try {
        await Promise.all([carregarLoja(), carregarCategorias(), carregarProdutos()]);
    } catch (erro) {
        mostrarAviso(erro.message);
        if (erro.status === 403) {
            mostrarSituacao("");
            return;
        }
    }
    document.getElementById("gestao-loja").hidden = false;
    formularioLoja.addEventListener("submit", salvarLoja);
    formularioProduto.addEventListener("submit", salvarProduto);
    botaoNovo.addEventListener("click", () => abrirFormulario(null));
    document.getElementById("botao-cancelar-produto").addEventListener("click", fecharFormulario);
    formularioProduto.addEventListener("keydown", (evento) => {
        if (evento.key === "Escape") {
            fecharFormulario();
        }
    });
}

iniciar();
