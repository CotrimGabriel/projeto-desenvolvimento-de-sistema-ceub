// Carrinho salvo no localStorage. Avisa as outras partes da página pelo evento "carrinho-alterado".

const CHAVE_CARRINHO = "carrinho";

export function lerCarrinho() {
    try {
        const salvo = JSON.parse(localStorage.getItem(CHAVE_CARRINHO));
        if (!Array.isArray(salvo)) {
            return [];
        }
        // Carrinhos da versão anterior guardavam "emoji" em vez de "imagem".
        return salvo.map((item) => ({ ...item, imagem: item.imagem || item.emoji || "🛍️" }));
    } catch (erro) {
        return [];
    }
}

function salvarCarrinho(carrinho) {
    try {
        localStorage.setItem(CHAVE_CARRINHO, JSON.stringify(carrinho));
    } catch (erro) {
        return false;
    } finally {
        window.dispatchEvent(new Event("carrinho-alterado"));
    }
    return true;
}

export function adicionarAoCarrinho(produto) {
    const carrinho = lerCarrinho();
    const item = carrinho.find((itemAtual) => itemAtual.id === produto.id);
    if (item) {
        item.quantidade += 1;
    } else {
        carrinho.push({
            id: produto.id,
            nome: produto.nome,
            preco: produto.preco,
            imagem: produto.imagem,
            loja: produto.loja,
            quantidade: 1,
        });
    }
    return salvarCarrinho(carrinho);
}

export function alterarQuantidade(id, variacao) {
    const carrinho = lerCarrinho();
    const item = carrinho.find((itemAtual) => itemAtual.id === id);
    if (!item) {
        return;
    }
    item.quantidade += variacao;
    salvarCarrinho(item.quantidade > 0 ? carrinho : carrinho.filter((itemAtual) => itemAtual.id !== id));
}

export function removerDoCarrinho(id) {
    salvarCarrinho(lerCarrinho().filter((item) => item.id !== id));
}

export function esvaziarCarrinho() {
    salvarCarrinho([]);
}

export function quantidadeTotal(carrinho = lerCarrinho()) {
    return carrinho.reduce((soma, item) => soma + item.quantidade, 0);
}

export function valorTotal(carrinho = lerCarrinho()) {
    return carrinho.reduce((soma, item) => soma + item.preco * item.quantidade, 0);
}

// Mantém o contador certo quando o carrinho muda em outra aba.
window.addEventListener("storage", (evento) => {
    if (evento.key === CHAVE_CARRINHO) {
        window.dispatchEvent(new Event("carrinho-alterado"));
    }
});
