import { alterarQuantidade, lerCarrinho, removerDoCarrinho, valorTotal } from "../carrinho.js";
import { criarBotao, criarElemento, criarImagemProduto, formatoMoeda } from "../interface.js";
import { montarMenu } from "../menu.js";

const itensCarrinho = document.getElementById("itens-carrinho");
const totalCarrinho = document.getElementById("total-carrinho");
const botaoFinalizar = document.getElementById("botao-finalizar");

function criarItem(item) {
    const linha = criarElemento("li", "item-carrinho");
    const cabecalho = criarElemento("div", "item-cabecalho");
    const nome = criarElemento("div", "item-nome");
    nome.append(criarElemento("span", "", item.nome), criarElemento("small", "card-loja", item.loja ? `Vendido por ${item.loja}` : ""));
    cabecalho.append(criarImagemProduto(item.imagem, item.nome, "item-imagem"), nome);

    const controles = criarElemento("div", "item-controles");
    const quantidade = criarElemento("span", "item-quantidade", item.quantidade);
    quantidade.setAttribute("aria-label", `Quantidade: ${item.quantidade}`);
    controles.append(
        criarBotao("−", "", () => alterarQuantidade(item.id, -1), `Diminuir ${item.nome}`),
        quantidade,
        criarBotao("+", "", () => alterarQuantidade(item.id, 1), `Aumentar ${item.nome}`),
        criarElemento("span", "item-subtotal", formatoMoeda.format(item.preco * item.quantidade)),
        criarBotao("Remover", "remover", () => removerDoCarrinho(item.id), `Remover ${item.nome}`)
    );

    linha.append(cabecalho, controles);
    return linha;
}

function mostrarCarrinho() {
    const carrinho = lerCarrinho();
    itensCarrinho.replaceChildren();
    if (carrinho.length === 0) {
        itensCarrinho.appendChild(criarElemento("li", "vazio", "Seu carrinho está vazio."));
    } else {
        carrinho.forEach((item) => itensCarrinho.appendChild(criarItem(item)));
    }
    totalCarrinho.textContent = formatoMoeda.format(valorTotal(carrinho));
    botaoFinalizar.hidden = carrinho.length === 0;
}

window.addEventListener("carrinho-alterado", mostrarCarrinho);
montarMenu();
mostrarCarrinho();
