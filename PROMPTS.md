# Registro de prompts relevantes

Registrar a data, o integrante, o prompt que gerou conteúdo aproveitado e o resultado efetivo da revisão. Não transcrever conversas inteiras nem incluir credenciais.

## 2026-12-08 - Maria Luiza - documentação e validação final da parte de catálogo

Prompt:
> Revisa a minha entrega de catálogo, layout e Docker e fecha a documentação: falta o plano usado, o relatório de validação e o README atualizado. Segue o que está em AGENTS.md e, se algum teste não passar com --shuffle, corrige antes de registrar os resultados.

Resultado: código e documentação gerados pela IA e revisados por mim. Faltavam, na branch `feat/livros-cadastro`, o plano usado em `docs/PLANO_CATALOGO_LAYOUT_DOCKER.md`, o registro do prompt de H2/H3, o relatório com o que foi executado e o README atualizado (o status ainda dizia 93 testes e H2/H3/H6 e Docker pendentes). Ao validar de verdade, `catalog/tests/unit/test_sqlite_path.py` falhou com a semente `--shuffle 5709384634`: o runner do Django troca `DATABASES["default"]["NAME"]` pelo banco em memória e o módulo de settings já estava carregado. O teste passou a recarregar o módulo antes de conferir o caminho, ficando independente da ordem. Executados: uv lock --check, uv sync --locked, django check, makemigrations --check, migrate, coverage run manage.py test --shuffle (113 testes, 36 unitários e 77 de integração), coverage report (100%, 503 instruções), ruff check, ruff format --check e os 6 hooks do pre-commit; também verificadas as sementes fixas 5709384634 e 1. Docker não está instalado nesta máquina, então build/up e a prova em clone limpo seguem pendentes e registrados como tal. Evidências em docs/VALIDACAO_CATALOGO_DOCKER.md e README atualizado.

## 2026-12-08 - Maria Luiza - busca e disponibilidade (H2/H3)

Prompt:
> Pode seguir com a busca e a disponibilidade dos livros, H2 e H3. Só exige login para buscar e reaproveita o mixin de bibliotecário que já existe, sem duplicar.

Resultado: código gerado pela IA e revisado por mim. Criados catalog/views.py (busca por title__icontains ou author__icontains, case-insensitive, com login obrigatório e paginação), catalog/urls.py, o template catalog/book_list.html com a mensagem "Nenhum livro encontrado" e a coluna de disponíveis calculada por available_copies (sem contador persistido), link Acervo na navegação e CSS do formulário de busca. Mixin de bibliotecário não foi necessário nesta parte, pois a busca é aberta a qualquer usuário autenticado. Testes em catalog/tests/unit/test_search.py e integration/test_book_search.py, incluindo o caso anônimo redirecionado para login. Suíte completa passou com 96 testes, 100% de cobertura (466 instruções), ruff, django check, migrations e os 6 hooks do pre-commit verdes. uv não estava no PATH do Windows e foi instalado via pip para executar a validação. Plano registrado em docs/PLANO_CATALOGO_LAYOUT_DOCKER.md.

## 2026-12-08 - Maria Luiza - Docker Compose

Prompt:
> Pode seguir com o Docker agora.

Resultado: código gerado pela IA e revisado por mim. Criados Dockerfile (python:3.12-slim com uv sincronizando uv.lock --locked, sem alterar pyproject.toml nem uv.lock), docker-compose.yml (porta 8000, migrate + seed_estante + seed_reader_demo idempotentes antes do servidor, variáveis SECRET_KEY/DEBUG/ALLOWED_HOSTS funcionais sem .env) e .dockerignore excluindo db.sqlite3, .venv e .git. O banco passou a aceitar caminho por DJANGO_SQLITE_PATH em config/settings.py, com /app/data/db.sqlite3 em volume persistente no Compose; fora do Docker nada muda. .env.example atualizado. Seção Docker adicionada ao README com a porta 8000. Testes unitários do caminho do banco em catalog/tests/unit/test_sqlite_path.py. Suíte com 113 testes, 100% de cobertura (503 instruções). IMPORTANTE: Docker não está instalado nesta máquina (nem Docker Desktop nem WSL2 com kernel), então o build e o docker compose up NÃO foram executados por mim; a validação em clone limpo com docker compose build --no-cache e up, abrindo localhost:8000 com as contas do README, ficou como verificação obrigatória para quem tiver Docker na equipe, idealmente em outra máquina.

## 2026-12-08 - Maria Luiza - cadastro e edição de livros (H6)

Prompt:
> Pode seguir com o cadastro e a edição de livros, H6. Reaproveita o mixin de bibliotecário que já existe.

Resultado: código gerado pela IA e revisado por mim. Criados catalog/forms.py (BookForm com total_copies mínimo 1 validado no form e já garantido pelo modelo e pela constraint do banco), views book_create e book_edit restritas a bibliotecário, template catalog/book_form.html, links de cadastrar e editar na navegação e no acervo, e o decorator librarian_required no catalog/views.py seguindo o padrão do mixin de loans.views.staff. Quantidade zero ou negativa é recusada sem salvar nada. O mixin original de loans não foi alterado; reutilizei apenas o padrão para não importar um módulo de outra app. Testes em catalog/tests/unit/test_book_form.py e integration/test_book_admin.py, incluindo leitor e anônimo recusados com conferência do banco, edição mantendo disponibilidade coerente e POST sem CSRF bloqueado. Como este PR parte da main sem o PR de busca ainda mesclado, incluí nesta branch o include de catalog.urls em config/urls.py e os testes de busca do PR anterior para a suíte completa fechar cobertura; o merge une as duas versões. Suíte com 111 testes passando com --shuffle, 100% de cobertura (503 instruções), ruff, django check, migrations e os 6 hooks do pre-commit verdes.

## 2026-12-07 - José - integração das entregas

Prompts:
> Aceitei o PR de Felipe
> Vamos lá
> Aprovei mais um PR dele

Resultado: integradas a esteira e H7–H10 na branch de H4/H5, mantendo os commits originais. Adotados loaned_at/returned_at, migrados os dados locais sem perda e unificadas as rotas e a navegação por papel. Um teste reproduziu duplicação dos dados de demonstração depois de renovar; corrigida a recarga para preservar o histórico. A suíte integrada passou com 93 testes e 100% de cobertura (447 instruções). Ruff, check, migrations e lock foram conferidos. A execução completa de pre-commit/pip-audit nesta revisão permanece pendente da instalação das novas dependências. Plano e evidências em docs/PLANO_INTEGRACAO.md e docs/VALIDACAO_INTEGRACAO.md.

## 2026-12-03 - José - preparação do primeiro commit

Prompt:
> Ok, então vamos começar e fazer o primeiro commit possível

Resultado: aproveitado para preparar a documentação inicial, o roteiro técnico, as instruções do assistente e as exclusões de arquivos locais. A implementação Django ainda não foi iniciada. A assinatura local do commit e o cadastro da chave pública no GitHub são verificações distintas.

## 2026-12-03 - José - ajuste do conteúdo inicial

Prompt:
> Acho bom nãao colocar a divisão ainda

Resultado: aceito. O commit inicial contém um roteiro técnico genérico, sem distribuição de tarefas ou de apresentação por integrante.

## 2026-12-03 - José - início da base de H1

Prompt:
> Pedi para ela enviar um novo convite. Agora vamos fazer algo mais para adiantar

Resultado: aproveitado para preparar o projeto Django, o usuário próprio com login por e-mail, cadastro público restrito a leitor, logout por POST e 28 métodos de teste separados em unitários e de integração. A implementação foi revisada estaticamente; execução do Django, conferência das migrations, cobertura e geração do uv.lock continuam pendentes de dependências. O plano técnico usado está em docs/PLANO_H1.md. Nenhuma divisão por integrante foi incluída.

## 2026-12-03 - José - validação de testes e migrations

Prompt:
> Agora os testes e as migrations

Resultado: validado após a instalação das dependências. Os 28 testes passaram com --shuffle e a cobertura da base atual foi de 100%. A migration inicial está aplicada, não há alterações de modelos sem migration e o uv.lock real corresponde ao pyproject.toml. Aceitos ajustes de formatação do Ruff em dois arquivos. O registro da execução está em docs/VALIDACAO_H1.md; Docker e pipeline ainda não fazem parte desta entrega.

## 2026-12-07 - José - consulta e renovação dos próprios empréstimos

Prompt:
> Podemos adiantar minha parte agor?

Complemento, ao confirmar se os modelos já haviam sido iniciados fora do GitHub:
> Ainda não; pode preparar a base mínima.

Resultado: aceito com a base mínima Book/Loan para implementar H4 e H5. A consulta é restrita ao leitor; a renovação acrescenta sete dias ao vencimento existente, apenas uma vez, e confere autorização, atraso, devolução e alteração concorrente. Foram incluídos migrations geradas pelo Django, testes e um comando de dados de demonstração que preserva registros existentes. O plano usado está em docs/PLANO_H4_H5.md; o contrato de integração está em docs/CONTRATO_MODELOS.md. A suíte completa passou com 68 testes e 100% de cobertura da base atual. Não foi incluída distribuição de tarefas por integrante.

## 2026-12-06 - Felipe - configuração da esteira de qualidade e pipeline CI

Prompt:
> Configurar a esteira de qualidade (pre-commit) e o pipeline no GitHub Actions sobre a base atual do repositório, sem conflitar com o código de H1 já entregue.

Resultado: aceito com ajustes — adicionado `pre-commit` ao grupo `dev` no `pyproject.toml` (com `uv.lock` atualizado), criado `.pre-commit-config.yaml` com `ruff-check --fix`, `ruff-format`, `pip-audit` (`args: ["."]`), `conventional-pre-commit` em `commit-msg` e hooks locais do Django e cobertura. O hook de cobertura foi ajustado para usar `uv run python -c` em vez de `bash -c` para funcionar tanto em Windows PowerShell quanto no Linux do CI. Criado `.github/workflows/ci.yml` validando lock, Conventional Commits no intervalo de push/PR, `pre-commit run --all-files` e publicação da cobertura. Todos os 6 hooks passaram em `uv run pre-commit run --all-files`. Detalhes em `docs/ESTEIRA_CI.md`.

## 2026-12-07 - Felipe - empréstimos, devoluções, atrasados (H7–H10) e dados iniciais

Prompt:
> Implementar a parte do Felipe segundo a divisão da equipe: contratos de Book e Loan, serviços de empréstimo/devolução/atrasados (H7, H8, H9 e H10), telas do bibliotecário, comando de dados iniciais com contas e cenários das três recusas, e testes unitários e de integração.

Resultado: aceito com ajustes — criados os modelos `catalog.Book` (disponibilidade calculada dinamicamente) e `loans.Loan` com migrations iniciais, serviços em `loans/services/lending.py`, views protegidas para bibliotecário em `loans/views/staff.py`, templates em `templates/loans/` e o comando idempotente `seed_estante`. Ajustadas linhas longas apontadas pelo Ruff em arquivos de teste. Suíte validada com 48 testes passando com `--shuffle`, 100% de cobertura (345 instruções, 0 não cobertas) e `pre-commit run --all-files` verde. Plano registrado em `docs/PLANO_LOANS.md`.

## 2026-12-08 - José - validação com Docker

Prompts: "Vamos instalar o Docker, é simples?", "Veio sem css" e relato da falha no teste do caminho do banco.

Resultado: corrigidas as pastas copiadas no Dockerfile, habilitado CSS na demonstração local e isolada a configuração de ambiente nos testes. Após reproduzir a falha, os 113 testes passaram com a mesma semente e cobertura de 100%. Evidências e limites em docs/VALIDACAO_DOCKER_JOSE.md.

## 2026-12-08 - Felipe - atualização final do README (status, demonstração e validação de commits no CI)

Prompt:
> Atualizar o README.md para refletir a validação concluída de Docker e CI na main, listar explicitamente as cinco histórias da demonstração (H2, H3, H7, H4 e H5), explicar como o pipeline valida as mensagens de commit e registrar a ressalva histórica do commit 27fbd23 sem reescrever o histórico.

Resultado: aceito — atualizado `README.md` com todos os itens da seção 10 (indicação de que nenhuma das 10 histórias ficou de fora, status atualizado com Docker validado em cópia nova e CI verde na `main`, lista das cinco histórias da demonstração, justificativa do `pip-audit` com `args: ["."]`, explicação da validação de Conventional Commits no workflow e registro transparente da ressalva do commit `27fbd23` preservado sem `force-push`). Validado com `pre-commit run --all-files`.

