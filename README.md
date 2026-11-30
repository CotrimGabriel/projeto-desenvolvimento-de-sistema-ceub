# Loja Tag: marketplace com taggeamento web

Projeto Final da disciplina de Desenvolvimento de Sistemas (CEUB). A Loja Tag é um marketplace com três personas (cliente, vendedor e administrador) em que a vitrine se reorganiza para cada visitante: as categorias em que ele mais clica passam a aparecer primeiro.

## Como executar

É preciso ter o Docker Desktop aberto e acesso à internet na primeira execução. Na pasta do projeto, rode:

```bash
docker compose up --build
```

Quando o terminal mostrar `Uvicorn running`, acesse:

- **Loja:** <http://localhost:8000>
- **Swagger:** <http://localhost:8000/docs>

Na primeira subida o banco é criado e populado com categorias, lojas, produtos e os usuários de demonstração. Não é preciso nenhum outro passo.

> **Atenção, se você já rodou a versão anterior:** o esquema do banco mudou. Rode `docker compose down -v` uma vez antes de subir, para apagar o banco antigo.

## Usuários de demonstração

| Usuário | Senha | Papel | Situação |
| --- | --- | --- | --- |
| `admin` | `admin123` | Administrador | Criado a partir de `ADMIN_USUARIO` e `ADMIN_SENHA` |
| `cliente` | `cliente123` | Cliente | |
| `vendedor` | `vendedor123` | Vendedor | Aprovado, loja **Mega Tech** |
| `ana.moda` | `ana123` | Vendedor | Aprovado, loja **Ateliê da Ana** |
| `casa.cia` | `casa123` | Vendedor | Aprovado, loja **Casa & Cia** |
| `esporte.total` | `esporte123` | Vendedor | Aprovado, loja **Esporte Total** |
| `letras` | `letras123` | Vendedor | Aprovado, loja **Letras & Jogos** |
| `novo.vendedor` | `novo123` | Vendedor | **Pendente**, loja **Empório Novo** (para testar a moderação) |

O catálogo inicial tem 8 categorias (Eletrônicos, Moda, Casa, Esporte, Livros, Beleza, Brinquedos e Games) e 46 produtos. São 44 na vitrine e 2 da loja pendente, que só aparecem depois da aprovação. Vários produtos têm mais de uma tag, por exemplo "Camiseta Básica" com Moda e Esporte.

## Personas

**Visitante (sem login).** Navega na vitrine, recebe o taggeamento pelo cookie anônimo e adiciona itens ao carrinho. Para finalizar a compra, precisa entrar ou se cadastrar.

**Cliente.** Faz cadastro e login, tem o menu com Loja, Carrinho (com contador), o próprio nome e Sair, e usa a página do carrinho e o checkout demonstrativo.

**Vendedor.** Herda tudo do cliente, inclusive comprar. Cadastra-se informando o nome da loja e fica **pendente** até um administrador aprovar. Depois de aprovado, a página "Minha loja" permite editar o nome e a descrição da loja e fazer o CRUD dos próprios produtos, escolhendo as tags entre as categorias criadas pelo administrador. Um vendedor pendente ou suspenso vê uma mensagem explicando a situação.

**Administrador.** Cria, renomeia e remove categorias. Nomes repetidos são recusados, sem diferenciar maiúsculas de minúsculas. Antes de remover uma categoria, a tela mostra quantos produtos a usam. O administrador também modera os vendedores: lista por status e aprova, suspende, reativa ou remove cada um. Os produtos de um vendedor suspenso ou removido somem da vitrine. Não existe cadastro público de administrador.

### Como a herança funciona

No backend, os usuários usam herança de tabela única do SQLAlchemy:

```text
Usuario
├── Cliente            papel = "cliente"
│   └── Vendedor       papel = "vendedor"
└── Administrador      papel = "administrador"
```

A dependência `exigir_papel("cliente")` usa `isinstance`. Como `Vendedor` herda de `Cliente`, toda rota que exige um cliente também aceita o vendedor, sem regra duplicada. O checkout, por exemplo, exige só `"cliente"`. No frontend, `js/auth.js` segue a mesma hierarquia, e o menu do vendedor é montado como o menu do cliente mais o item "Minha loja" (`js/menu.js`).

## Como funciona o taggeamento

1. Na primeira visita, o backend cria um ID anônimo e o grava no cookie `visitante_id`.
2. Cada clique em um produto, ou em "Adicionar ao carrinho", soma 1 ponto a **cada** categoria daquele produto (upsert na tabela `interesses`).
3. O ranking do visitante põe primeiro a categoria com mais cliques. No empate, vem a clicada mais recentemente.
4. Cada produto fica na posição da sua categoria mais bem colocada no ranking.
5. O filtro por categoria e a busca por nome só escolhem os produtos. Quem define a ordem é o taggeamento.
6. Cada clique também é enviado para `window.dataLayer`, o que deixa o projeto pronto para o Google Tag Manager.

A vitrine só mostra produtos de vendedores aprovados. O ranking não aparece mais na tela, mas continua salvo no banco e é devolvido por `POST /api/eventos/clique`, o que ajuda a testar pelo Swagger.

## Autenticação

- As senhas são guardadas com bcrypt e nunca em texto puro.
- O login (`POST /api/auth/login`) devolve um JWT válido por 2 horas, com o ID e o papel do usuário. O navegador o guarda no `sessionStorage`.
- Usuário inexistente e senha errada recebem a mesma mensagem e levam o mesmo tempo, graças a um hash falso. Assim a resposta não revela quais usuários existem.
- A cada requisição, o backend confere se o papel do token ainda bate com o do banco. Um vendedor removido perde a sessão na hora.
- Cada página protegida redireciona para o login ou mostra "Acesso negado", e o backend bloqueia a rota do mesmo jeito (401 sem login, 403 sem o papel certo).

## Checkout demonstrativo

O checkout **não processa pagamento e não guarda nada**. O cliente informa o endereço e escolhe cartão, Pix ou boleto só como opção. Nenhum dado de cartão é pedido, e a API recusa qualquer campo a mais no corpo. O backend confere se os produtos ainda estão na vitrine, recalcula o total com os preços do banco e devolve um número de pedido fictício (ex.: `LT-20261130-A1B2C3`). Em seguida, o carrinho é esvaziado. Um aviso de demonstração fica visível na página.

## Páginas

| Página | Quem acessa | O que faz |
| --- | --- | --- |
| `index.html` | Todos | Vitrine com taggeamento, tags, loja, filtro e busca |
| `login.html` | Todos | Login de qualquer papel. Volta para a página que pediu o login |
| `cadastro.html` | Visitante | Cadastro de cliente ou de vendedor (com o nome da loja) |
| `carrinho.html` | Todos | Altera quantidades, remove itens e leva ao checkout |
| `checkout.html` | Cliente e vendedor | Endereço, forma de pagamento e confirmação fictícia |
| `minha-loja.html` | Vendedor aprovado | Dados da loja e CRUD dos produtos |
| `admin.html` | Administrador | Categorias e moderação de vendedores |

## Rotas da API

| Método | Rota | Papel exigido | Descrição |
| --- | --- | --- | --- |
| `POST` | `/api/auth/login` | Público | Login. Devolve o token JWT e os dados do usuário |
| `POST` | `/api/auth/cadastro` | Público | Cadastra um cliente |
| `POST` | `/api/auth/cadastro/vendedor` | Público | Cadastra um vendedor (pendente) |
| `GET` | `/api/auth/me` | Qualquer usuário logado | Mostra o usuário logado |
| `GET` | `/api/produtos` | Público | Vitrine ordenada pelo visitante (`?categoria_id=` e `?busca=`) |
| `POST` | `/api/eventos/clique` | Público | Registra um clique e devolve o ranking do visitante |
| `GET` | `/api/categorias` | Público | Lista as categorias e quantos produtos usam cada uma |
| `POST` | `/api/checkout` | Cliente (e vendedor) | Checkout demonstrativo |
| `GET` | `/api/minha-loja` | Vendedor aprovado | Mostra a loja |
| `PUT` | `/api/minha-loja` | Vendedor aprovado | Edita o nome e a descrição da loja |
| `GET` | `/api/minha-loja/produtos` | Vendedor aprovado | Lista os próprios produtos |
| `POST` | `/api/minha-loja/produtos` | Vendedor aprovado | Cria um produto |
| `PUT` | `/api/minha-loja/produtos/{id}` | Vendedor aprovado | Edita um produto próprio (de outra loja: 404) |
| `DELETE` | `/api/minha-loja/produtos/{id}` | Vendedor aprovado | Remove um produto próprio (de outra loja: 404) |
| `GET` | `/api/admin/categorias` | Administrador | Lista as categorias |
| `POST` | `/api/admin/categorias` | Administrador | Cria uma categoria (duplicada: 409) |
| `PUT` | `/api/admin/categorias/{id}` | Administrador | Renomeia uma categoria |
| `DELETE` | `/api/admin/categorias/{id}` | Administrador | Remove a categoria dos produtos, dos interesses e do banco |
| `GET` | `/api/admin/vendedores` | Administrador | Lista os vendedores (`?status=pendente\|aprovado\|suspenso`) |
| `POST` | `/api/admin/vendedores/{id}/aprovar` | Administrador | Aprova um vendedor pendente |
| `POST` | `/api/admin/vendedores/{id}/suspender` | Administrador | Suspende um vendedor |
| `POST` | `/api/admin/vendedores/{id}/reativar` | Administrador | Reativa um vendedor suspenso |
| `DELETE` | `/api/admin/vendedores/{id}` | Administrador | Remove o vendedor, a loja e os produtos dele |

No Swagger, clique em **Authorize** e entre com um dos usuários de demonstração para testar as rotas protegidas.

## Estrutura

```text
projeto-desenvolvimento-de-sistema-ceub/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── dados_ficticios.py        # script opcional: visitantes e cliques fictícios
│   └── app/
│       ├── main.py               # cria o FastAPI, registra os routers, handlers de erro, estáticos
│       ├── config.py             # variáveis de ambiente
│       ├── database.py           # engine, sessão e Base
│       ├── seed.py               # dados iniciais (idempotente, com advisory lock)
│       ├── models/               # Usuario/Cliente/Vendedor/Administrador, Loja, Produto, Categoria, Visitante, Interesse
│       ├── schemas/              # modelos Pydantic de entrada e saída
│       ├── repositories/         # consultas ao banco, sem regra de negócio
│       ├── services/             # regras: autenticação, vitrine, categorias, lojas, moderação, checkout
│       ├── controllers/          # routers FastAPI finos
│       └── core/
│           ├── excecoes.py       # erros de negócio (convertidos em HTTP num único handler)
│           ├── security.py       # bcrypt e JWT
│           └── dependencies.py   # obter_sessao, obter_visitante, usuario_logado, exigir_papel(...)
├── frontend/
│   ├── index.html, login.html, cadastro.html, carrinho.html,
│   │   checkout.html, minha-loja.html, admin.html
│   ├── style.css
│   └── js/
│       ├── api.js                # fetch com token e tratamento de erros
│       ├── auth.js               # sessão, papéis e guarda de página
│       ├── carrinho.js           # carrinho no localStorage
│       ├── menu.js               # menu conforme o papel
│       ├── interface.js          # funções de interface compartilhadas
│       └── paginas/              # um módulo por página
├── docker-compose.yml
└── README.md
```

As camadas seguem uma regra simples. Os controllers só validam a entrada, chamam um service e devolvem o schema. Os services têm as regras de negócio e não conhecem o FastAPI. Os repositories fazem as consultas. Os erros de negócio são exceções próprias (`NaoEncontrado`, `Conflito`, `AcessoNegado`...), traduzidas em 404, 409, 403... por um único handler em `main.py`. Há também um handler genérico para erros 500.

## Roteiros de teste

### Visitante

1. Abra <http://localhost:8000>. A vitrine mostra os 44 produtos, cada um com as suas tags e o nome da loja.
2. Clique duas vezes em um produto de Livros. Livros sobe para o início da vitrine, com uma animação.
3. Clique três vezes em "Camiseta Básica" (Moda e Esporte). As duas categorias ganham pontos, e os produtos de Moda e de Esporte sobem.
4. Recarregue a página. A ordem continua a mesma. Em outro navegador, a ordem começa do zero.
5. Escolha "Games" no filtro e depois busque "livro". Só aparecem os produtos correspondentes, ainda na ordem do taggeamento.
6. No console do navegador, digite `window.dataLayer` para ver os eventos.
7. Adicione produtos ao carrinho. O contador do menu aumenta. Abra o **Carrinho**, altere as quantidades e clique em **Finalizar compra**. A loja pede para entrar ou se cadastrar.

### Cliente

1. Na tela de login, clique em **Cadastre-se**, escolha "Comprar (cliente)" e crie a conta. Você volta direto para o checkout.
2. Tente confirmar com o formulário vazio. Os campos com problema ficam marcados.
3. Preencha o endereço, escolha Pix e confirme. Aparece o número do pedido fictício, e o carrinho fica vazio.
4. Abra `minha-loja.html` ou `admin.html`. A tela mostra "Acesso negado", e a API responde 403.
5. Também dá para usar a conta pronta `cliente` / `cliente123`.

### Vendedor pendente

1. Entre com `novo.vendedor` / `novo123`. O menu tem "Minha loja".
2. Abra **Minha loja**. A página explica que a loja aguarda aprovação e não deixa gerenciar nada.
3. Ele pode comprar normalmente, porque também é cliente.
4. Para um vendedor novo, use **Cadastrar** → "Vender e comprar (vendedor)" e informe o nome da loja.

### Administrador

1. Entre com `admin` / `admin123`. Você vai direto para **Administração**.
2. Em Vendedores, filtre por "Pendentes" e aprove **Nina Rocha** (Empório Novo). Os produtos dela aparecem na vitrine.
3. Crie a categoria **Pets**. Tente criar "pets" de novo: o nome é recusado.
4. Suspenda **Bruno Alves** (Esporte Total). Os produtos dele somem da vitrine. Reative-o para que voltem.

### Vendedor aprovado

1. Entre com `vendedor` / `vendedor123` e abra **Minha loja**.
2. Altere a descrição da loja e salve.
3. Clique em **Novo produto**, crie "Caminha para Pet" com o emoji 🐶 (ou uma URL `https://...`) e marque **Pets** e **Casa**.
4. Na vitrine, o produto aparece com as duas tags.
5. Pelo Swagger, tente `PUT /api/minha-loja/produtos/{id}` com o ID de um produto de outra loja. A resposta é 404.

### Remoção de categoria

1. Como administrador, clique em **Remover** na categoria Pets. A confirmação mostra quantos produtos a usam.
2. Confirme. A tag some do produto, que continua na vitrine só com "Casa", e os interesses dos visitantes em Pets são apagados.

### Administrador pelo Swagger

1. Abra <http://localhost:8000/docs>, clique em **Authorize** e entre com `admin` / `admin123`.
2. Teste `GET /api/admin/vendedores` e `GET /api/admin/categorias`.

## Dados fictícios (opcional)

Para simular o histórico de outros visitantes, com o projeto rodando, execute em outro terminal:

```bash
docker compose exec app python dados_ficticios.py
```

O script cria 60 visitantes fictícios com cerca de 800 cliques espalhados pelos últimos 90 dias, além dos administradores `maria.gerente` / `maria123` e `joao.estoque` / `joao123`. Pode ser rodado de novo sem duplicar nada.

## Tecnologias

- **Backend:** Python 3.12, FastAPI e SQLAlchemy 2
- **Autenticação:** bcrypt para as senhas e JWT (PyJWT) para a sessão
- **Frontend:** HTML, CSS e JavaScript puros, com módulos ES (`<script type="module">`), sem framework nem bundler
- **Banco de dados:** PostgreSQL 16
- **Infraestrutura:** Docker e Docker Compose. A imagem é construída a partir de `backend/Dockerfile`, e as dependências ficam em `backend/requirements.txt`.

## Como parar

Para parar os containers:

```bash
docker compose down
```

Para parar e apagar também os dados do banco (os dados de demonstração voltam na próxima subida):

```bash
docker compose down -v
```
