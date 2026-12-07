# Validação de H4 e H5 - 07/12/2026

## Escopo entregue

- Consulta exclusiva dos próprios empréstimos, com datas e destaque dos atrasados.
- Renovação uma única vez por mais sete dias a partir do vencimento existente.
- Recusa de atraso, devolução, repetição, acesso alheio, papel incorreto e alteração concorrente.
- Base mínima Book/Loan e migrations geradas pelo Django.
- Dados de demonstração para dois leitores e um bibliotecário, preservando registros existentes.

As demais histórias e o conjunto completo de infraestrutura do trabalho ainda não estão concluídos. Este relatório não comprova Docker, pre-commit nem pipeline.

## Resultado da suíte completa

| Verificação | Resultado |
| --- | --- |
| Runner padrão do Django com --shuffle | 68 testes passaram, nenhum pulado |
| Unitários | 17 testes |
| Integração | 51 testes |
| Cobertura | 100%; 261 instruções, 0 não cobertas |
| manage.py check | Nenhum problema identificado |
| makemigrations --check | No changes detected |
| migrate --check | Nenhuma migration pendente |
| uv lock --check --offline | Lock coerente com pyproject.toml |
| Ruff check | All checks passed |
| Ruff format --check | 53 arquivos já formatados |

Semente da última execução com --shuffle: 4150344221. O Django criou e destruiu o banco isolado da suíte; os testes não dependem das contas do banco de desenvolvimento.

Os casos conferem respostas HTTP e o estado do banco nas recusas de autorização. Os testes de concorrência inserem uma alteração real no banco entre a leitura e a atualização, verificando que o pedido original não sobrescreve a renovação ou devolução ocorrida nesse intervalo.

## Ambiente e comandos

Python 3.12.16, Django 5.2.20, uv 0.13.12, coverage 7.18.0 e Ruff 0.17.6, com SQLite e dependências já travadas no uv.lock. Não foi adicionada dependência nesta entrega.

Depois de uv sync --locked --offline e uv lock --check --offline, foram executados por uv run --locked --offline --no-sync:

```text
python manage.py check
python manage.py makemigrations --check
python manage.py migrate --check
coverage run manage.py test --shuffle
coverage report
ruff check .
ruff format --check .
```

O cache do uv foi direcionado para a pasta de trabalho apenas no ambiente do assistente. O projeto mantém as configurações normais para execução local.

## Migrations e demonstração

catalog.0001_initial e loans.0001_initial foram geradas pelo Django e aplicadas com sucesso no banco de desenvolvimento. A suíte também as aplica ao criar seu banco de testes.

O comando seed_reader_demo foi executado no banco local e criou cinco cenários. Os testes verificam sua execução repetida sem redefinir senha ou renovação e a reversão das criações quando uma conta reservada já tem papel incompatível.

Para demonstrar, executar o comando documentado no README, entrar como leitor@estante.test e abrir /meus-emprestimos/. Renovar o empréstimo de prazo aberto funciona uma vez; repetir o POST é recusado. Os registros do outro leitor não aparecem, e o bibliotecário não acessa a área exclusiva de leitor.
