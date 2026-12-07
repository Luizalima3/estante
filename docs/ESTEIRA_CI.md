# Esteira de qualidade e pipeline de CI

## Objetivo

Configurar e validar a esteira local (`pre-commit`) e o pipeline de integração contínua (`.github/workflows/ci.yml`) sobre a base Django 5.2 de H1, atendendo às seções 6 e 7 da especificação sem alterar modelos, views ou templates existentes.

## Decisões

- Adicionar `pre-commit` ao grupo `dev` no `pyproject.toml` e atualizar `uv.lock` via `uv add --dev pre-commit`.
- Configurar `default_install_hook_types: [pre-commit, commit-msg]` em `.pre-commit-config.yaml` para que `pre-commit install --install-hooks` instale automaticamente o hook de Conventional Commits.
- Usar `ruff-check --fix` e `ruff-format` (`astral-sh/ruff-pre-commit`), `pip-audit` com `args: ["."]` (`pypa/pip-audit`) e `conventional-pre-commit` no estágio `commit-msg` (`compilerla/conventional-pre-commit`), com revisões atualizadas via `pre-commit autoupdate`.
- Usar `uv run python -c` no hook local de cobertura (executando `coverage run manage.py test --shuffle` e `coverage report`) em vez de `bash -c`, garantindo compatibilidade tanto no Windows PowerShell quanto no Ubuntu do GitHub Actions.
- Validar mensagens de commit no workflow `.github/workflows/ci.yml` apenas para os commits não-merge do intervalo recebido no `push` ou `pull_request` (`git rev-list --no-merges` + `pre-commit run conventional-pre-commit --hook-stage commit-msg --commit-msg-filename`), evitando depender de histórico antigo e cumprindo a verificação exigida na seção 7.
- Publicar o relatório de cobertura no `GITHUB_STEP_SUMMARY` e como artefato (`coverage-report.txt` e `coverage.xml`).

## Validação local (2026-12-06)

- Ambiente: Windows, Python 3.12.16 (via `uv 0.13.13`), `pre-commit 4.7.0`.
- `uv lock --check`: consistente (`Resolved 18 packages`).
- `uv run pre-commit install --install-hooks`: instalou `.git/hooks/pre-commit` e `.git/hooks/commit-msg`.
- `uv run pre-commit run --all-files`: todos os 6 hooks passaram (`ruff check`, `ruff format`, `pip-audit`, `django check`, `migrations pendentes`, `cobertura de testes`).
- `pip-audit` (`--verbose`): `No known vulnerabilities found`.
- `conventional-pre-commit` (`--hook-stage commit-msg`): passou com mensagem convencional de teste.
- Execução remota no GitHub Actions: a ser confirmada após `git push` e abertura do Pull Request.
