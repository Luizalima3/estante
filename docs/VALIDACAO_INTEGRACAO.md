# Validação da integração — 7 de dezembro de 2026

Integração de H1/H4/H5 com a esteira e H7–H10, preservando o histórico original das duas entregas. Plano: [PLANO_INTEGRACAO.md](PLANO_INTEGRACAO.md).

O PR #5 foi mesclado em ci/esteira-qualidade, não em main. A branch feat/meus-emprestimos incorpora esse merge e a main atual para reunir as entregas no PR #4, cuja base é main.

## Resultado executado

Ambiente Windows, Python 3.12.16, Django 5.2.20, coverage 7.18.0 e Ruff 0.17.6. Executados diretamente no ambiente virtual existente:

```powershell
.venv\Scripts\python.exe -m coverage run manage.py test --shuffle=4655805257
.venv\Scripts\python.exe -m coverage report
.venv\Scripts\python.exe -m ruff check .
.venv\Scripts\python.exe -m ruff format --check .
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py makemigrations --check
.venv\Scripts\python.exe manage.py migrate --check
```

93 testes passaram, sem pulos: 27 unitários e 66 de integração. Cobertura de 100% das 447 instruções consideradas, sem instruções descobertas. As exclusões e fail_under=95 seguem pyproject.toml. Ruff, check e a conferência de migrations passaram. uv lock --check --offline confirmou o lock com 18 pacotes; foi usado cache gravável dentro do workspace.

## Compatibilidade e regressões

- Banco novo: todas as migrations aplicadas pelo runner de testes.
- Banco com campos antigos: teste renomeia as colunas para borrowed_on/returned_on, executa a conversão e confere os dados preservados.
- Banco local existente: feito backup antes de migrate. Comparação de todas as linhas antes/depois confirmou as mesmas três contas, cinco livros e cinco empréstimos, normalizando somente os nomes das colunas.
- Fluxo HTTP completo: bibliotecário registra, leitor consulta e renova, bibliotecário devolve, leitor tem nova renovação recusada sem alteração do registro. A disponibilidade é conferida em cada etapa.
- As URLs antigas de consulta e renovação continuam atendendo.
- Um teste de regressão reproduziu duplicação em seed_estante ao recarregar dados depois de renovar. Corrigida a identificação dos registros existentes por livro/leitor, preservando o histórico e sem recriar empréstimo não renovado.

Os testes originais das duas entregas foram mantidos, adaptando os nomes de campos e a interface comum dos modelos.

## Limites da conferência

pre-commit não está instalado neste ambiente virtual. A tentativa de uv sync --locked foi bloqueada por falha de DNS ao baixar dependências. A execução completa dos hooks, inclusive pip-audit e Conventional Commits pelo hook, não foi concluída nesta integração. Os resultados anteriores em ESTEIRA_CI.md correspondem à entrega original do colega. Depois de publicar a branch, conferir o GitHub Actions para esta revisão; não considerar a execução anterior da main como evidência desta integração.

Para completar em ambiente com acesso às dependências:

```powershell
uv sync --locked
uv run --locked pre-commit run --all-files
```
