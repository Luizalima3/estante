# Validação local de H1

Escopo: base Django, cadastro público de leitor, login por e-mail e logout por POST. Este registro não comprova as demais histórias, Docker, pre-commit ou pipeline, ainda pendentes.

## Ambiente

- Windows, Python 3.12.16 e Django 5.2.20.
- uv 0.13.12; ambiente instalado por uv sync --locked.
- coverage 7.18.0 e Ruff 0.17.6.
- Dependências resolvidas no uv.lock real, conferido com uv lock --check --offline.

## Resultados

| Verificação | Resultado |
| --- | --- |
| uv sync --locked --offline | Ambiente corresponde ao lock |
| uv lock --check --offline | Lock corresponde ao pyproject.toml |
| Django check | Nenhum problema identificado |
| makemigrations --check | No changes detected |
| migrate --check | Nenhuma migration pendente |
| showmigrations accounts | 0001_initial aplicada |
| Runner do Django com --shuffle | 28 testes passaram; nenhum pulado |
| Cobertura | 100%; 114 instruções, 0 não cobertas |
| Ruff check | All checks passed |
| Ruff format --check | 25 arquivos já formatados |

São 7 testes unitários e 21 de integração. A última execução registrada usou a semente de embaralhamento 5275871478. A suíte criou e destruiu seu próprio banco de testes.

A cobertura usa as exclusões do pyproject.toml e fail_under = 95. Migrations, testes, manage.py e configurações não entram no percentual, conforme a especificação.

## Execução

Depois da sincronização e da conferência do lock, os comandos abaixo foram executados com uv run --locked --offline --no-sync, usando o ambiente já instalado:

```text
python manage.py check
python manage.py makemigrations --check
python manage.py migrate --check
coverage run manage.py test --shuffle
coverage report
ruff check .
ruff format --check .
```

No ambiente de execução do assistente foi usado um diretório de cache do uv dentro da pasta de trabalho para evitar falha de gravação no cache padrão. Essa configuração não altera o projeto nem as dependências.

## Ajustes realizados

O Ruff solicitou formatação em accounts/migrations/0001_initial.py e config/settings.py. Os dois arquivos foram formatados; a verificação final de formatação e as verificações do Django passaram. Não foi necessário alterar a lógica de autenticação nem gerar outra migration.
