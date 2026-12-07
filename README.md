# Estante

Sistema para controlar o empréstimo de livros de uma pequena biblioteca: quais livros existem, quem está com cada um e quando ele precisa ser devolvido.

Trabalho final da disciplina de Rapid Application Development (RAD), Tecnólogo em Sistemas para Internet, Instituto Federal da Paraíba (IFPB).

## Integrantes

| Nome completo | Usuário no GitHub |
|---|---|
| Felipe Antonio Ramalho Macedo | [@felipemcd](https://github.com/felipemcd) |
| José Correia da Cruz Júnior | [@JoseJunior07](https://github.com/JoseJunior07) |
| Maria Luiza Silva de Lima | [@Luizalima3](https://github.com/Luizalima3) |

## Proposta

Documento de proposta aprovado: [Proposta do Estante](https://docs.google.com/document/d/1znie3VcopI_trMqjv8hiiJ2V90iyBxGLUQKxv4c1AJw/edit).

## Usuários e o que cada um pode fazer

| Papel | O que pode fazer |
|---|---|
| Leitor | Criar a própria conta, buscar livros no acervo, ver se há exemplar disponível, consultar os próprios empréstimos e renovar um empréstimo. Não vê empréstimos de outros leitores e não altera o acervo. |
| Bibliotecário | Cadastrar e editar livros, registrar empréstimos e devoluções, consultar todos os empréstimos e a lista de atrasados. |

**Regras do sistema:** o empréstimo dura 14 dias; pode ser renovado uma única vez, por mais 7 dias; cada leitor pode ter no máximo 3 livros ao mesmo tempo.

## Histórias de usuário

**H1.** Como leitor, quero criar minha conta, para poder acompanhar meus empréstimos.
_Critério:_ depois de criar a conta, o leitor entra no sistema com seu e-mail e senha.

**H2.** Como leitor, quero buscar livros por título ou autor, para saber se a biblioteca tem o livro que procuro.
_Critério:_ a busca mostra os livros cujo título ou autor contém o termo digitado.

**H3.** Como leitor, quero ver quantos exemplares de um livro estão disponíveis, para saber se vale a pena ir à biblioteca buscá-lo.
_Critério:_ disponíveis = total de exemplares menos os empréstimos em aberto daquele livro.

**H4.** Como leitor, quero ver meus empréstimos com a data de devolução, para não atrasar a entrega.
_Critério:_ o leitor vê somente os próprios empréstimos; os atrasados aparecem destacados.

**H5.** Como leitor, quero renovar um empréstimo, para ficar mais 7 dias com o livro.
_Critério de recusa:_ a renovação é recusada quando o empréstimo já está atrasado ou já foi renovado uma vez.

**H6.** Como bibliotecário, quero cadastrar um livro informando a quantidade de exemplares, para que os leitores o encontrem na busca.
_Critério:_ a quantidade de exemplares precisa ser de pelo menos 1.

**H7.** Como bibliotecário, quero registrar o empréstimo de um livro para um leitor, para saber com quem está cada exemplar.
_Critério de recusa:_ o empréstimo é recusado quando o livro não tem nenhum exemplar disponível.

**H8.** Como bibliotecário, quero conferir a situação do leitor no momento do empréstimo, para não emprestar a quem já está com livros demais ou em atraso.
_Critério de recusa:_ o empréstimo é recusado quando o leitor já tem 3 livros em aberto ou tem algum empréstimo atrasado.

**H9.** Como bibliotecário, quero registrar a devolução de um livro, para que o exemplar volte a ficar disponível.
_Critério:_ após a devolução, a quantidade disponível do livro aumenta em 1.

**H10.** Como bibliotecário, quero ver a lista de empréstimos atrasados, para cobrar os leitores.
_Critério:_ a lista mostra leitor, livro e dias de atraso, do maior atraso para o menor.

## As três recusas

| História | O que o sistema não deixa acontecer | Onde está implementada |
|---|---|---|
| H5 | Renovar empréstimo atrasado ou já renovado | _(pendente: `loans/services/renewals.py`)_ |
| H7 | Emprestar livro sem exemplar disponível | `loans/services/lending.py` (`create_loan`) e `loans/views/staff.py` (`StaffLoanCreateView`) |
| H8 | Emprestar para leitor com 3 livros em aberto ou com atraso | `loans/services/lending.py` (`create_loan`, `get_reader_status`) e `loans/views/staff.py` (`StaffLoanCreateView`) |

## Tecnologia

Django 5.2 com templates Django (sem front-end separado), Python 3.12, SQLite, uv para dependências e Docker Compose para subir o sistema.

## Desenvolvimento

- [Roteiro inicial: base Django e cadastro](docs/INICIO_PROJETO.md).
- [Resultado da validação local de H1](docs/VALIDACAO_H1.md).
- [Esteira de qualidade e pipeline CI](docs/ESTEIRA_CI.md).
- [Plano técnico de empréstimos, devoluções, atrasados e dados iniciais (H7–H10)](docs/PLANO_LOANS.md).
- [Registro de prompts relevantes](PROMPTS.md).
- [Orientações de desenvolvimento para assistentes](AGENTS.md).

## Status

Implementadas e validadas localmente:

- **H1** (cadastro de leitor, login por e-mail e logout por POST).
- **H7, H8, H9 e H10** (registro de empréstimos por 14 dias com bloqueio por indisponibilidade, limite de 3 livros ou atraso; registro de devolução por POST com idempotência; lista de atrasados ordenada do maior atraso para o menor; contrato compartilhado de `catalog.Book` e `loans.Loan`).
- **Esteira de qualidade e CI** (`.pre-commit-config.yaml` e `.github/workflows/ci.yml`).
- **Dados iniciais** (`manage.py seed_estante`) com contas por papel e cenários das três recusas.

**Cobertura atual:** **100%** (345 instruções, 0 não cobertas) com **48 testes** (unitários e de integração separados) passando com `--shuffle` e nenhum teste pulado.

**Histórias ainda pendentes (da proposta de 10 histórias):** H2, H3 e H6 (telas/views de catálogo) e H4 e H5 (telas/serviços do leitor), além de `Dockerfile` e `docker-compose.yml`.

## Dados iniciais e contas de demonstração

Para carregar os dados iniciais (comando idempotente; pode ser executado mais de uma vez sem duplicar registros):

```powershell
uv run --locked python manage.py seed_estante
```

Todas as contas de demonstração usam a senha `Estante123!`:

| Papel | E-mail | Senha | Cenário pronto nos dados iniciais |
|---|---|---|---|
| Bibliotecário | `bibliotecario@estante.local` | `Estante123!` | Acesso a `/emprestimos/`, `/emprestimos/novo/` e `/emprestimos/atrasados/` |
| Leitor | `ana@estante.local` | `Estante123!` | 1 empréstimo em dia não renovado (H4/H5 permitido) e 1 já renovado (recusa H5) |
| Leitor | `bruno@estante.local` | `Estante123!` | 1 empréstimo atrasado há 5 dias com o único exemplar de *Vidas Secas* (recusas H5, H7 e H8; lista H10) |
| Leitor | `carla@estante.local` | `Estante123!` | 3 empréstimos em aberto em dia (recusa H8 por limite de 3 livros) |
| Leitor | `diego@estante.local` | `Estante123!` | 1 empréstimo atrasado há 12 dias (ordenação H10: 12 dias antes de 5 dias) e 1 devolvido |
| Leitor | `elena@estante.local` | `Estante123!` | Sem empréstimos em aberto (pronta para demonstrar empréstimo permitido em H7) |

## Cinco histórias da demonstração

Conforme o roteiro de apresentação do grupo:

1. **H2** — Busca de livros por título ou autor.
2. **H3** — Visualização da quantidade de exemplares disponíveis.
3. **H7** — Registro de empréstimo (e demonstração ao vivo da recusa sem exemplar disponível, usando *Vidas Secas*).
4. **H4** — Consulta dos próprios empréstimos pelo leitor com destaque para atrasados.
5. **H5** — Renovação de empréstimo por mais 7 dias.

## Esteira de qualidade e pipeline (CI)

O repositório usa `pre-commit` (`.pre-commit-config.yaml`) com `default_install_hook_types: [pre-commit, commit-msg]`, rodando:

- **Formatação e lint:** `ruff-check --fix` e `ruff-format`.
- **Auditoria de vulnerabilidades:** `pip-audit` com `args: ["."]`. Escolhemos `args: ["."]` para auditar diretamente as dependências declaradas no `pyproject.toml` sem manter um arquivo `requirements-audit.txt` separado no repositório, evitando dessincronização entre entregas paralelas da equipe.
- **Conventional Commits:** `conventional-pre-commit` no estágio `commit-msg`.
- **Verificações Django e cobertura:** hooks locais executando `manage.py check`, `manage.py makemigrations --check` e `coverage run manage.py test --shuffle` seguido de `coverage report` (com `fail_under = 95` e exclusões no `pyproject.toml`).

Para instalar os hooks e rodar a esteira localmente:

```powershell
uv sync --locked
uv run pre-commit install --install-hooks
uv run pre-commit run --all-files
```

### Como o pipeline valida as mensagens de commit

Como `pre-commit run --all-files` executa apenas os hooks de arquivo (e não o estágio `commit-msg`), o workflow `.github/workflows/ci.yml` (acionado em `push` e `pull_request` com `fetch-depth: 0`) adiciona um passo dedicado antes da esteira:

1. Calcula o intervalo de revisões recebidas no evento (`base..head` em `pull_request`; `before..after` em `push`, ou a partir do `merge-base` com `origin/main` quando uma nova branch é publicada).
2. Lista os commits não-merge do intervalo com `git rev-list --no-merges`.
3. Extrai a mensagem completa de cada commit com `git log -1 --pretty=%B` para um arquivo temporário e valida com `uv run pre-commit run conventional-pre-commit --hook-stage commit-msg --commit-msg-filename <arquivo>`.

Além disso, o pipeline valida `uv lock --check`, roda `uv run pre-commit run --all-files`, executa a suíte de testes com `--shuffle` e publica o relatório de cobertura no resumo da execução (`GITHUB_STEP_SUMMARY`) e como artefato (`coverage-report`).

## Executar, testar e ver cobertura

Com Python 3.12 ou superior e `uv` instalados, na raiz do projeto:

```powershell
uv sync --locked
uv lock --check
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check
uv run --locked python manage.py migrate
uv run --locked python manage.py seed_estante
uv run --locked coverage run manage.py test --shuffle
uv run --locked coverage report
uv run --locked python manage.py runserver
```

O comando `uv sync --locked` instala as versões já registradas no `uv.lock`. Ao alterar dependências com `uv`, incluir o lock atualizado no mesmo commit.

- Início: http://127.0.0.1:8000/
- Cadastro: http://127.0.0.1:8000/contas/cadastro/
- Login: http://127.0.0.1:8000/contas/entrar/
- Empréstimos (bibliotecário): http://127.0.0.1:8000/emprestimos/
- Novo empréstimo (bibliotecário): http://127.0.0.1:8000/emprestimos/novo/
- Atrasados (bibliotecário): http://127.0.0.1:8000/emprestimos/atrasados/
- Logout: formulário de saída da navegação, enviado por POST.

O formulário público cria somente leitores. Os campos de papel e privilégios não fazem parte do formulário. As senhas usam o hash e a validação do Django; e-mails são normalizados e não podem se repetir, inclusive variando maiúsculas e minúsculas.

A configuração padrão é apenas para desenvolvimento local. O `.env.example` lista as variáveis aceitas; o Django não carrega esse arquivo automaticamente. Para usar uma cópia `.env` pelo `uv`, executar `uv run --env-file .env python manage.py runserver`. Não reutilizar a chave de desenvolvimento em uma publicação.
