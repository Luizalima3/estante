# Validação de catálogo, layout e Docker — 08/12/2026

Entrega de H2 (busca), H3 (disponibilidade), H6 (cadastro e edição de livros),
navegação por papel e configuração de Docker Compose. Plano efetivamente usado:
[PLANO_CATALOGO_LAYOUT_DOCKER.md](PLANO_CATALOGO_LAYOUT_DOCKER.md). Os modelos
`catalog.Book` e `loans.Loan` e o contrato em
[CONTRATO_MODELOS.md](CONTRATO_MODELOS.md) não foram alterados; nenhuma migration
de modelo foi criada nesta entrega.

## Ambiente

Windows, Python 3.12.10, Django 5.2.20, uv 0.13.13, coverage 7.18.0 e Ruff
0.17.6, com SQLite e as dependências travadas em `uv.lock`. O uv não estava no
`PATH` e foi instalado no Python 3.12 (`py -3.12 -m pip install uv`); por isso
os comandos abaixo usam `py -3.12 -m uv`, equivalente a `uv` na documentação do
projeto.

## Resultados executados

| Verificação | Comando (com `py -3.12 -m uv run --locked`) | Resultado |
| --- | --- | --- |
| Dependências | `uv lock --check` | `Resolved 18 packages`; lock coerente |
| Sincronização | `uv sync --locked` | `Checked 17 packages` |
| Django | `python manage.py check` | Nenhum problema identificado |
| Migrations | `python manage.py makemigrations --check --dry-run` | `No changes detected` |
| Banco local | `python manage.py migrate` | Todas as migrations aplicadas, sem pendências |
| Suíte completa | `coverage run manage.py test --shuffle` | 113 testes, nenhum pulado, `OK` |
| Cobertura | `coverage report` | 100%: 503 instruções, 0 não cobertas (`fail_under = 95`) |
| Lint | `ruff check .` | `All checks passed!` |
| Formatação | `ruff format --check .` | 82 arquivos já formatados |
| Esteira local | `pre-commit run --all-files` | 6 hooks passaram |

Os 113 testes são 36 unitários (`accounts`, `catalog` e `loans`) e 77 de
integração. A última execução com semente gerada usou `6933118671`; também
passaram as sementes fixas `5709384634` e `1`. O banco de testes é isolado pelo
runner do Django e não depende do banco de desenvolvimento. `pre-commit`
executou os hooks `ruff check`, `ruff format`, `pip-audit`, `django check`,
`migrations pendentes` e `cobertura de testes`, todos aprovados nesta revisão.

## Correção encontrada na validação

`catalog/tests/unit/test_sqlite_path.py` falhava com `--shuffle` quando a
sorte colocava `test_caminho_padrao_do_banco_e_db_sqlite3_na_raiz` depois de
outros testes: o runner do Django substitui `DATABASES["default"]["NAME"]` pelo
banco em memória e o módulo `config.settings` já estava carregado. O teste agora
recarrega o módulo antes de comparar com `db.sqlite3`, tornando a ordem
irrelevante. A falha foi reproduzida com a semente `5709384634` e a correção
foi confirmada com essa semente e com execuções adicionais.

## Bloqueios e verificações pendentes

- Docker não está instalado nesta máquina (`docker --version` falha; não há
  Docker Desktop nem WSL2 com kernel utilizável). `Dockerfile`,
  `docker-compose.yml`, `.dockerignore`, a variável `DJANGO_SQLITE_PATH` e as
  seções do README foram escritas e revisadas, mas `docker compose build
  --no-cache` e `docker compose up` **não foram executados**. A validação em
  clone limpa, abrindo `http://localhost:8000` com as contas de demonstração do
  README, continua obrigatória para quem tiver Docker na equipe.
- A execução remota do `.github/workflows/ci.yml` depende de push/PR e não foi
  observada nesta revisão; a esteira local `pre-commit` foi executada
  integralmente, ao contrário do registrado em
  [VALIDACAO_INTEGRACAO.md](VALIDACAO_INTEGRACAO.md).
- Nenhum resultado de teste, cobertura ou hook foi transcrito de entregas
  anteriores: os números acima vêm das execuções desta revisão.
