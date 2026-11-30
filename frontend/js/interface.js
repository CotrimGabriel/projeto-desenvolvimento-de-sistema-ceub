// Pequenas funções de interface usadas por todas as páginas.

export const formatoMoeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

const QUANTIDADE_CORES = 8;
let temporizadorAviso;

export function criarElemento(tag, classe, texto) {
    const elemento = document.createElement(tag);
    if (classe) {
        elemento.className = classe;
    }
    if (texto !== undefined) {
        elemento.textContent = texto;
    }
    return elemento;
}

export function criarBotao(texto, classe, acao, rotulo) {
    const botao = criarElemento("button", classe, texto);
    botao.type = "button";
    if (rotulo) {
        botao.setAttribute("aria-label", rotulo);
    }
    botao.addEventListener("click", acao);
    return botao;
}

export function mostrarAviso(mensagem) {
    const aviso = document.getElementById("aviso");
    if (!aviso) {
        return;
    }
    aviso.textContent = mensagem;
    aviso.classList.add("visivel");
    clearTimeout(temporizadorAviso);
    temporizadorAviso = setTimeout(() => aviso.classList.remove("visivel"), 3000);
}

export function ehUrl(texto) {
    return /^https?:\/\//i.test(texto || "");
}

// O produto tem um emoji ou a URL de uma imagem.
export function criarImagemProduto(imagem, nome, classe = "card-emoji") {
    const caixa = criarElemento("div", classe);
    if (ehUrl(imagem)) {
        const foto = document.createElement("img");
        foto.src = imagem;
        foto.alt = nome;
        foto.loading = "lazy";
        caixa.appendChild(foto);
    } else {
        caixa.textContent = imagem;
        caixa.setAttribute("aria-hidden", "true");
    }
    return caixa;
}

export function classeDaCategoria(categoriaId) {
    return `cor-${categoriaId % QUANTIDADE_CORES}`;
}

export function criarTags(categorias) {
    const lista = criarElemento("ul", "tags");
    lista.setAttribute("aria-label", "Categorias");
    categorias.forEach((categoria) => {
        lista.appendChild(criarElemento("li", `tag ${classeDaCategoria(categoria.id)}`, categoria.nome));
    });
    return lista;
}

export function mostrarAcessoNegado(mensagem) {
    const principal = document.querySelector("main");
    const secao = criarElemento("section", "painel mensagem-pagina");
    secao.setAttribute("role", "alert");
    const link = criarElemento("a", "botao-principal", "Voltar para a loja");
    link.href = "index.html";
    secao.append(criarElemento("h2", "", "Acesso negado"), criarElemento("p", "", mensagem), link);
    principal.replaceChildren(secao);
}

// Marca o campo como inválido para leitores de tela e mostra a mensagem logo abaixo dele.
export function marcarCampo(campo, mensagem) {
    const idErro = `${campo.id}-erro`;
    let erro = document.getElementById(idErro);
    if (!erro) {
        erro = criarElemento("span", "erro-campo");
        erro.id = idErro;
        campo.insertAdjacentElement("afterend", erro);
    }
    erro.textContent = mensagem || "";
    if (mensagem) {
        campo.setAttribute("aria-invalid", "true");
        campo.setAttribute("aria-describedby", idErro);
        // O erro some assim que a pessoa começa a corrigir o campo.
        campo.addEventListener("input", () => marcarCampo(campo, ""), { once: true });
    } else {
        campo.removeAttribute("aria-invalid");
        campo.removeAttribute("aria-describedby");
    }
    return !mensagem;
}
