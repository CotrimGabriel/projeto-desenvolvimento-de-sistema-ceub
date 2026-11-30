// Administração: categorias e moderação de vendedores. Só o administrador chega aqui.

import { requisitar } from "../api.js";
import { protegerPagina } from "../auth.js";
import { classeDaCategoria, criarBotao, criarElemento, marcarCampo, mostrarAviso } from "../interface.js";
import { montarMenu } from "../menu.js";

const formularioCategoria = document.getElementById("formulario-categoria");
const campoCategoria = document.getElementById("campo-categoria");
const erroCategoria = document.getElementById("erro-categoria");
const listaCategorias = document.getElementById("lista-categorias");
const filtroStatus = document.getElementById("filtro-status");
const tabelaVendedores = document.getElementById("tabela-vendedores");

const NOMES_STATUS = { pendente: "Pendente", aprovado: "Aprovado", suspenso: "Suspenso" };

// Quais ações aparecem para cada status (o backend confere as mesmas regras).
const ACOES_POR_STATUS = {
    pendente: ["aprovar", "suspender"],
    aprovado: ["suspender"],
    suspenso: ["reativar"],
};
const NOMES_ACOES = { aprovar: "Aprovar", suspender: "Suspender", reativar: "Reativar" };

function textoProdutos(quantidade) {
    return quantidade === 1 ? "1 produto" : `${quantidade} produtos`;
}

// ---------- Categorias ----------

async function carregarCategorias() {
    const categorias = await requisitar("/api/admin/categorias");
    listaCategorias.replaceChildren();
    if (categorias.length === 0) {
        listaCategorias.appendChild(criarElemento("li", "vazio", "Nenhuma categoria cadastrada."));
    }
    categorias.forEach((categoria) => listaCategorias.appendChild(criarLinhaCategoria(categoria)));
}

function criarLinhaCategoria(categoria) {
    const linha = criarElemento("li", "item-gestao");
    const dados = criarElemento("div", "item-gestao-dados");
    dados.append(
        criarElemento("span", `tag ${classeDaCategoria(categoria.id)}`, categoria.nome),
        criarElemento("span", "dica", textoProdutos(categoria.quantidade_produtos))
    );
    const acoes = criarElemento("div", "item-gestao-acoes");
    acoes.append(
        criarBotao("Renomear", "botao-secundario", () => editarCategoria(linha, categoria), `Renomear ${categoria.nome}`),
        criarBotao("Remover", "botao-perigo", () => removerCategoria(categoria), `Remover ${categoria.nome}`)
    );
    linha.append(dados, acoes);
    return linha;
}

function editarCategoria(linha, categoria) {
    const formulario = criarElemento("form", "formulario-linha");
    formulario.noValidate = true;
    const campo = document.createElement("input");
    campo.type = "text";
    campo.maxLength = 50;
    campo.value = categoria.nome;
    campo.id = `renomear-${categoria.id}`;
    campo.setAttribute("aria-label", `Novo nome para ${categoria.nome}`);
    const cancelar = () => linha.replaceWith(criarLinhaCategoria(categoria));

    formulario.append(
        campo,
        criarElemento("button", "botao-principal", "Salvar"),
        criarBotao("Cancelar", "botao-secundario", cancelar)
    );
    formulario.addEventListener("keydown", (evento) => {
        if (evento.key === "Escape") {
            cancelar();
        }
    });
    formulario.addEventListener("submit", async (evento) => {
        evento.preventDefault();
        const nome = campo.value.trim();
        if (!marcarCampo(campo, nome.length >= 2 ? "" : "Use pelo menos 2 letras.")) {
            return;
        }
        try {
            await requisitar(`/api/admin/categorias/${categoria.id}`, { metodo: "PUT", corpo: { nome } });
            mostrarAviso(`Categoria renomeada para "${nome}".`);
            await carregarCategorias();
        } catch (erro) {
            marcarCampo(campo, erro.message);
            campo.focus();
        }
    });
    linha.replaceChildren(formulario);
    campo.focus();
    campo.select();
}

async function criarCategoria(evento) {
    evento.preventDefault();
    erroCategoria.textContent = "";
    const nome = campoCategoria.value.trim();
    if (!marcarCampo(campoCategoria, nome.length >= 2 ? "" : "Use pelo menos 2 letras.")) {
        campoCategoria.focus();
        return;
    }
    try {
        await requisitar("/api/admin/categorias", { metodo: "POST", corpo: { nome } });
        formularioCategoria.reset();
        mostrarAviso(`Categoria "${nome}" criada.`);
        await carregarCategorias();
    } catch (erro) {
        erroCategoria.textContent = erro.message;
        campoCategoria.focus();
    }
}

async function removerCategoria(categoria) {
    const uso = categoria.quantidade_produtos === 0
        ? "Nenhum produto usa esta categoria."
        : `${textoProdutos(categoria.quantidade_produtos)} ${categoria.quantidade_produtos === 1 ? "usa" : "usam"} esta categoria e vão perder a tag.`;
    if (!confirm(`Remover a categoria "${categoria.nome}"?\n\n${uso}\nOs interesses dos visitantes nesta categoria também serão apagados.`)) {
        return;
    }
    try {
        await requisitar(`/api/admin/categorias/${categoria.id}`, { metodo: "DELETE" });
        mostrarAviso(`Categoria "${categoria.nome}" removida.`);
        await carregarCategorias();
    } catch (erro) {
        mostrarAviso(erro.message);
    }
}

// ---------- Vendedores ----------

async function carregarVendedores() {
    const status = filtroStatus.value;
    const vendedores = await requisitar(status ? `/api/admin/vendedores?status=${status}` : "/api/admin/vendedores");
    tabelaVendedores.replaceChildren();
    if (vendedores.length === 0) {
        const linha = criarElemento("tr", "");
        const celula = criarElemento("td", "vazio", "Nenhum vendedor encontrado.");
        celula.colSpan = 5;
        linha.appendChild(celula);
        tabelaVendedores.appendChild(linha);
    }
    vendedores.forEach((vendedor) => tabelaVendedores.appendChild(criarLinhaVendedor(vendedor)));
}

function criarLinhaVendedor(vendedor) {
    const linha = criarElemento("tr", "");
    const quem = criarElemento("td", "");
    quem.append(criarElemento("strong", "", vendedor.nome), criarElemento("small", "dica", ` @${vendedor.usuario}`));

    const status = criarElemento("td", "");
    status.appendChild(criarElemento("span", `status status-${vendedor.status}`, NOMES_STATUS[vendedor.status]));

    const acoes = criarElemento("td", "item-gestao-acoes");
    (ACOES_POR_STATUS[vendedor.status] || []).forEach((acao) => {
        acoes.appendChild(
            criarBotao(NOMES_ACOES[acao], "botao-secundario", () => mudarStatus(vendedor, acao), `${NOMES_ACOES[acao]} ${vendedor.nome}`)
        );
    });
    acoes.appendChild(criarBotao("Remover", "botao-perigo", () => removerVendedor(vendedor), `Remover ${vendedor.nome}`));

    linha.append(quem, criarElemento("td", "", vendedor.loja || "—"), criarElemento("td", "", vendedor.quantidade_produtos), status, acoes);
    return linha;
}

async function mudarStatus(vendedor, acao) {
    try {
        const atualizado = await requisitar(`/api/admin/vendedores/${vendedor.id}/${acao}`, { metodo: "POST" });
        mostrarAviso(`${vendedor.loja || vendedor.nome}: ${NOMES_STATUS[atualizado.status].toLowerCase()}.`);
        await carregarVendedores();
    } catch (erro) {
        mostrarAviso(erro.message);
    }
}

async function removerVendedor(vendedor) {
    const mensagem = `Remover o vendedor ${vendedor.nome} (@${vendedor.usuario})?\n\nA loja "${vendedor.loja}" e ${textoProdutos(vendedor.quantidade_produtos)} serão apagados. Esta ação não pode ser desfeita.`;
    if (!confirm(mensagem)) {
        return;
    }
    try {
        await requisitar(`/api/admin/vendedores/${vendedor.id}`, { metodo: "DELETE" });
        mostrarAviso("Vendedor removido.");
        await Promise.all([carregarVendedores(), carregarCategorias()]);
    } catch (erro) {
        mostrarAviso(erro.message);
    }
}

async function iniciar() {
    montarMenu();
    const usuario = await protegerPagina("administrador");
    if (!usuario) {
        return;
    }
    try {
        await Promise.all([carregarCategorias(), carregarVendedores()]);
    } catch (erro) {
        mostrarAviso(erro.message);
    }
    document.getElementById("area-admin").hidden = false;
    formularioCategoria.addEventListener("submit", criarCategoria);
    filtroStatus.addEventListener("change", () => carregarVendedores().catch((erro) => mostrarAviso(erro.message)));
}

iniciar();
