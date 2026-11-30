// Menu fixo no topo, montado conforme o papel do usuário logado.

import { linkDeLogin, sair, usuarioAtual } from "./auth.js";
import { quantidadeTotal } from "./carrinho.js";
import { criarBotao, criarElemento } from "./interface.js";

const LOJA = { texto: "Loja", href: "index.html" };
const CARRINHO = { texto: "Carrinho", href: "carrinho.html", contador: true };
const MINHA_LOJA = { texto: "Minha loja", href: "minha-loja.html" };
const ADMINISTRACAO = { texto: "Administração", href: "admin.html" };

// O menu do vendedor é o do cliente com "Minha loja" a mais.
const ITENS_POR_PAPEL = {
    visitante: () => [LOJA, CARRINHO],
    cliente: () => [LOJA, CARRINHO],
    vendedor: () => [...ITENS_POR_PAPEL.cliente(), MINHA_LOJA],
    administrador: () => [LOJA, ADMINISTRACAO],
};

function paginaAtual() {
    return location.pathname.split("/").pop() || "index.html";
}

function criarLink(item) {
    const link = criarElemento("a", "link-menu", item.texto);
    link.href = item.href;
    if (item.href === paginaAtual()) {
        link.setAttribute("aria-current", "page");
    }
    if (item.contador) {
        const contador = criarElemento("span", "contador-carrinho", "0");
        contador.id = "contador-carrinho";
        link.append(" ", contador);
    }
    return link;
}

function atualizarContador() {
    const contador = document.getElementById("contador-carrinho");
    if (!contador) {
        return;
    }
    const quantidade = quantidadeTotal();
    contador.textContent = quantidade;
    contador.closest("a").setAttribute("aria-label", `Carrinho com ${quantidade} ${quantidade === 1 ? "item" : "itens"}`);
}

function criarAreaDoUsuario(usuario) {
    const area = criarElemento("div", "menu-usuario");
    if (usuario) {
        area.append(
            criarElemento("span", "nome-usuario", `Olá, ${usuario.nome}`),
            criarBotao("Sair", "link-topo", () => {
                sair();
                location.href = "index.html";
            })
        );
    } else {
        const entrar = criarElemento("a", "link-topo", "Entrar");
        entrar.href = paginaAtual() === "login.html" ? "login.html" : linkDeLogin(paginaAtual());
        const cadastrar = criarElemento("a", "link-topo link-destaque", "Cadastrar");
        cadastrar.href = "cadastro.html";
        area.append(entrar, cadastrar);
    }
    return area;
}

export function montarMenu() {
    const topo = document.getElementById("menu");
    const usuario = usuarioAtual();
    const papel = usuario ? usuario.papel : "visitante";

    const marca = criarElemento("a", "marca");
    marca.href = "index.html";
    marca.append(criarElemento("strong", "", "Loja Tag"), criarElemento("span", "", "A vitrine se organiza conforme os seus cliques."));

    const navegacao = criarElemento("nav", "navegacao");
    navegacao.setAttribute("aria-label", "Menu principal");
    const lista = criarElemento("ul", "");
    (ITENS_POR_PAPEL[papel] || ITENS_POR_PAPEL.visitante)().forEach((item) => {
        const linha = criarElemento("li", "");
        linha.appendChild(criarLink(item));
        lista.appendChild(linha);
    });
    navegacao.appendChild(lista);

    topo.replaceChildren(marca, navegacao, criarAreaDoUsuario(usuario));
    atualizarContador();
}

window.addEventListener("carrinho-alterado", atualizarContador);
window.addEventListener("sessao-alterada", montarMenu);
