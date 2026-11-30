// Vitrine: a ordem vem do taggeamento; o filtro e a busca só escolhem o que aparece.

import { requisitar } from "../api.js";
import { adicionarAoCarrinho } from "../carrinho.js";
import { criarElemento, criarImagemProduto, criarTags, formatoMoeda, mostrarAviso } from "../interface.js";
import { montarMenu } from "../menu.js";

const vitrine = document.getElementById("vitrine");
const filtroCategoria = document.getElementById("filtro-categoria");
const campoBusca = document.getElementById("campo-busca");
const resultado = document.getElementById("resultado");

const cards = new Map();

let ultimaAtualizacao = 0;
let cliquesPendentes = 0;
let temporizadorBusca;

window.dataLayer = window.dataLayer || [];

function criarCard(produto) {
    const card = criarElemento("article", "card");
    card.tabIndex = 0;
    card.dataset.id = produto.id;
    card.setAttribute("aria-label", `${produto.nome}, ${formatoMoeda.format(produto.preco)}, vendido por ${produto.loja}`);

    const botao = criarElemento("button", "botao-principal", "Adicionar ao carrinho");
    botao.type = "button";
    botao.setAttribute("aria-label", `Adicionar ${produto.nome} ao carrinho`);

    card.append(
        criarTags(produto.categorias),
        criarImagemProduto(produto.imagem, produto.nome),
        criarElemento("h3", "", produto.nome),
        criarElemento("p", "card-loja", `Vendido por ${produto.loja}`),
        criarElemento("p", "card-preco", formatoMoeda.format(produto.preco)),
        botao
    );

    card.addEventListener("click", () => registrarClique(produto, "clique_card"));
    card.addEventListener("keydown", (evento) => {
        if (evento.key === "Enter" && evento.target === card) {
            registrarClique(produto, "clique_card");
        }
    });
    botao.addEventListener("click", (evento) => {
        evento.stopPropagation();
        if (adicionarAoCarrinho(produto)) {
            mostrarAviso(`${produto.nome} foi adicionado ao carrinho.`);
        } else {
            mostrarAviso("Não foi possível salvar o carrinho neste navegador.");
        }
        registrarClique(produto, "adicionar_carrinho");
    });

    return card;
}

function mostrarProdutos(produtos) {
    const posicoesAntigas = new Map();
    cards.forEach((card, id) => {
        if (card.isConnected) {
            posicoesAntigas.set(id, card.getBoundingClientRect());
        }
    });
    const elementoFocado = document.activeElement;

    const visiveis = new Set();
    produtos.forEach((produto) => {
        if (!cards.has(produto.id)) {
            cards.set(produto.id, criarCard(produto));
        }
        visiveis.add(produto.id);
        vitrine.appendChild(cards.get(produto.id));
    });
    cards.forEach((card, id) => {
        if (!visiveis.has(id)) {
            card.remove();
        }
    });

    if (elementoFocado && vitrine.contains(elementoFocado)) {
        elementoFocado.focus({ preventScroll: true });
    }

    visiveis.forEach((id) => animarCard(cards.get(id), posicoesAntigas.get(id)));
    resultado.textContent = produtos.length === 0
        ? "Nenhum produto encontrado."
        : `${produtos.length} ${produtos.length === 1 ? "produto" : "produtos"}`;
}

// Animação de reordenação: o card sai da posição antiga e desliza até a nova.
function animarCard(card, posicaoAntiga) {
    if (!posicaoAntiga) {
        return;
    }
    const posicaoNova = card.getBoundingClientRect();
    const deslocamentoX = posicaoAntiga.left - posicaoNova.left;
    const deslocamentoY = posicaoAntiga.top - posicaoNova.top;
    if (deslocamentoX === 0 && deslocamentoY === 0) {
        return;
    }

    card.classList.remove("movendo");
    card.style.transform = `translate(${deslocamentoX}px, ${deslocamentoY}px)`;
    requestAnimationFrame(() => {
        requestAnimationFrame(() => {
            card.classList.add("movendo");
            card.style.transform = "";
        });
    });
}

function montarEndereco() {
    const parametros = new URLSearchParams();
    if (filtroCategoria.value) {
        parametros.set("categoria_id", filtroCategoria.value);
    }
    const busca = campoBusca.value.trim();
    if (busca) {
        parametros.set("busca", busca);
    }
    const texto = parametros.toString();
    return texto ? `/api/produtos?${texto}` : "/api/produtos";
}

async function carregarTela() {
    const numero = ++ultimaAtualizacao;
    try {
        const produtos = await requisitar(montarEndereco());
        if (numero === ultimaAtualizacao) {
            mostrarProdutos(produtos);
        }
    } catch (erro) {
        mostrarAviso("Não foi possível carregar a loja. Tente novamente.");
    }
}

async function carregarCategorias() {
    try {
        const categorias = await requisitar("/api/categorias");
        categorias.forEach((categoria) => {
            const opcao = criarElemento("option", "", categoria.nome);
            opcao.value = categoria.id;
            filtroCategoria.appendChild(opcao);
        });
    } catch (erro) {
        mostrarAviso("Não foi possível carregar as categorias.");
    }
}

async function registrarClique(produto, acao) {
    window.dataLayer.push({
        event: "clique_produto",
        acao: acao,
        produto_id: produto.id,
        produto_nome: produto.nome,
        categorias: produto.categorias.map((categoria) => categoria.nome),
        loja: produto.loja,
    });

    cliquesPendentes += 1;
    try {
        await requisitar("/api/eventos/clique", { metodo: "POST", corpo: { produto_id: produto.id } });
    } catch (erro) {
        mostrarAviso(erro.message);
    } finally {
        cliquesPendentes -= 1;
    }

    if (cliquesPendentes === 0) {
        await carregarTela();
    }
}

filtroCategoria.addEventListener("change", carregarTela);
campoBusca.addEventListener("input", () => {
    clearTimeout(temporizadorBusca);
    temporizadorBusca = setTimeout(carregarTela, 250);
});

montarMenu();
carregarCategorias();
carregarTela();
