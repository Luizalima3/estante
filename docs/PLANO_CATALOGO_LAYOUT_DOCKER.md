# Plano de catálogo (H2/H3/H6), layout e Docker

Plano usado para completar as histórias ainda pendentes sem alterar o que já
está entregue (H1, H4, H5 e H7–H10). Os modelos `catalog.Book` e `loans.Loan`
permanecem como no contrato; nenhuma migration de modelo é necessária.

## Parte 1 — Busca e disponibilidade (H2 e H3)

- View de busca em `catalog/views.py`, acessível por `/livros/?q=termo`, com
  link na navegação e opção de buscar a partir da home.
- Requisição de login: leitor ou bibliotecário autenticado pode buscar;
  anônimo é redirecionado para a entrada. Teste cobre o caso anônimo.
- Filtro case-insensitive por trecho: `title__icontains` OU `author__icontains`.
- Sem resultado: mensagem compreensível na própria página de acervo.
- Cada resultado exibe "disponíveis X de Y", calculado por `available_copies`
  (total menos empréstimos em aberto). Nenhum contador persistido.
- Reutilizar o mixin de bibliotecário já existente em `loans.views.staff`
  quando necessário; não duplicar permissões.
- Testes: unitários do filtro/modelo e de integração por HTTP.

## Parte 2 — Cadastro e edição de livros (H6)

- `BookForm` com título, autor e `total_copies` (mínimo 1) validado no form,
  no modelo e pela constraint do banco. Zero ou negativo é recusado sem salvar.
- Create e edit restritos a bibliotecário (mixin existente), exclusivos por POST
  para alterar dados, com CSRF.
- Leitor e anônimo recebem recusa; testes conferem resposta e estado do banco.
- Edição preserva dados e disponibilidade coerentes.
- Links de "Cadastrar livro" e "Editar" na navegação e no acervo do
  bibliotecário.

## Parte 3 — Docker

- `Dockerfile` com Python 3.12 e uv, `uv sync --locked` na imagem, sem alterar
  `pyproject.toml` nem `uv.lock`.
- `.dockerignore` excluindo `db.sqlite3`, `.venv` e `.git`.
- `docker-compose.yml` rodando migrate + seed_estante (idempotente) + servidor
  na porta 8000, com SECRET_KEY/DEBUG/ALLOWED_HOSTS funcionais no contêiner
  sem depender de `.env` criado à mão.
- Banco SQLite em caminho gravável pelo contêiner.
- Validação em clone limpo com `docker compose build --no-cache` e
  `docker compose up` por quem tem Docker, pois o ambiente de desenvolvimento
  da entrega pode não executá-lo.

## Parte 4 — Layout

- Refinar `base.html`, navegação por papel e estilos compartilhados em
  `static/`; as telas de loans e accounts continuam herdando `base.html`.

## Partes 5 e 6 — Testes e documentação

- Testes de catálogo separados em `tests/unit` e `tests/integration`.
- Suíte com `--shuffle`, cobertura acima de 95% e pre-commit verde a cada parte.
- README completo (Docker, portas, contas por papel, cobertura, recusas,
  demonstração de H2, H3, H7, H4 e H5) e PROMPTS.md atualizado por parte.
