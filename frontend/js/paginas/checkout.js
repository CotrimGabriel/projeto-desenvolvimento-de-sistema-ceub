// Checkout DEMONSTRATIVO: só cliente (ou vendedor, que herda do cliente) chega aqui.

import { requisitar } from "../api.js";
import { protegerPagina } from "../auth.js";
import { esvaziarCarrinho, lerCarrinho, valorTotal } from "../carrinho.js";
import { criarElemento, formatoMoeda, marcarCampo } from "../interface.js";
import { montarMenu } from "../menu.js";

const NOMES_PAGAMENTO = { cartao: "Cartão de crédito", pix: "Pix", boleto: "Boleto" };

const areaCheckout = document.getElementById("area-checkout");
const carrinhoVazio = document.getElementById("carrinho-vazio");
const confirmacao = document.getElementById("confirmacao");
const formulario = document.getElementById("formulario-checkout");
const erroCheckout = document.getElementById("erro-checkout");
const erroPagamento = document.getElementById("erro-pagamento");
const botaoConfirmar = document.getElementById("botao-confirmar");

const campos = {
    destinatario: document.getElementById("campo-destinatario"),
    cep: document.getElementById("campo-cep"),
    rua: document.getElementById("campo-rua"),
    numero: document.getElementById("campo-numero"),
    complemento: document.getElementById("campo-complemento"),
    cidade: document.getElementById("campo-cidade"),
    uf: document.getElementById("campo-uf"),
};

const REGRAS = {
    destinatario: [(valor) => valor.length >= 3, "Informe o nome de quem vai receber."],
    cep: [(valor) => /^\d{5}-?\d{3}$/.test(valor), "Informe um CEP com 8 números."],
    rua: [(valor) => valor.length >= 2, "Informe a rua."],
    numero: [(valor) => valor.length >= 1, "Informe o número."],
    cidade: [(valor) => valor.length >= 2, "Informe a cidade."],
    uf: [(valor) => /^[A-Za-z]{2}$/.test(valor), "Informe a UF com 2 letras."],
};

function mostrarResumo(carrinho) {
    const lista = document.getElementById("resumo-itens");
    lista.replaceChildren();
    carrinho.forEach((item) => {
        const linha = criarElemento("li", "item-carrinho item-resumo");
        linha.append(
            criarElemento("span", "", `${item.quantidade} × ${item.nome}`),
            criarElemento("span", "", formatoMoeda.format(item.preco * item.quantidade))
        );
        lista.appendChild(linha);
    });
    document.getElementById("resumo-total").textContent = formatoMoeda.format(valorTotal(carrinho));
}

function pagamentoEscolhido() {
    const opcao = formulario.querySelector("input[name='pagamento']:checked");
    return opcao ? opcao.value : null;
}

function validar() {
    let valido = true;
    Object.entries(REGRAS).forEach(([nome, [regra, mensagem]]) => {
        valido = marcarCampo(campos[nome], regra(campos[nome].value.trim()) ? "" : mensagem) && valido;
    });
    erroPagamento.textContent = pagamentoEscolhido() ? "" : "Escolha uma forma de pagamento.";
    valido = valido && Boolean(pagamentoEscolhido());

    const primeiroInvalido = formulario.querySelector("[aria-invalid='true']");
    if (primeiroInvalido) {
        primeiroInvalido.focus();
    } else if (!pagamentoEscolhido()) {
        formulario.querySelector("input[name='pagamento']").focus();
    }
    return valido;
}

async function confirmarPedido(evento) {
    evento.preventDefault();
    erroCheckout.textContent = "";
    if (!validar()) {
        return;
    }

    const carrinho = lerCarrinho();
    const endereco = Object.fromEntries(Object.entries(campos).map(([nome, campo]) => [nome, campo.value.trim()]));
    endereco.uf = endereco.uf.toUpperCase();

    botaoConfirmar.disabled = true;
    try {
        const pedido = await requisitar("/api/checkout", {
            metodo: "POST",
            corpo: {
                itens: carrinho.map((item) => ({ produto_id: item.id, quantidade: item.quantidade })),
                endereco: endereco,
                forma_pagamento: pagamentoEscolhido(),
            },
        });
        esvaziarCarrinho();
        mostrarConfirmacao(pedido);
    } catch (erro) {
        erroCheckout.textContent = erro.message;
    } finally {
        botaoConfirmar.disabled = false;
    }
}

function mostrarConfirmacao(pedido) {
    document.getElementById("numero-pedido").textContent = pedido.numero_pedido;
    const itens = pedido.quantidade_itens === 1 ? "1 item" : `${pedido.quantidade_itens} itens`;
    document.getElementById("detalhes-pedido").textContent =
        `${itens} · Total de ${formatoMoeda.format(pedido.total)} · Pagamento: ${NOMES_PAGAMENTO[pedido.forma_pagamento]}`;
    document.getElementById("aviso-pedido").textContent = pedido.aviso;
    areaCheckout.hidden = true;
    confirmacao.hidden = false;
    confirmacao.focus();
}

async function iniciar() {
    montarMenu();
    const usuario = await protegerPagina("cliente");
    if (!usuario) {
        return;
    }
    const carrinho = lerCarrinho();
    if (carrinho.length === 0) {
        carrinhoVazio.hidden = false;
        return;
    }
    campos.destinatario.value = usuario.nome;
    mostrarResumo(carrinho);
    areaCheckout.hidden = false;
    formulario.addEventListener("submit", confirmarPedido);
    formulario.querySelectorAll("input[name='pagamento']").forEach((opcao) => {
        opcao.addEventListener("change", () => {
            erroPagamento.textContent = "";
        });
    });
}

iniciar();
