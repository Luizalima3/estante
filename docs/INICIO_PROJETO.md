# Estante - roteiro inicial de desenvolvimento

Objetivo: preparar a base Django e iniciar H1, com cadastro e autenticação por e-mail. Este documento é um roteiro; os comandos previstos ainda precisam ser executados e validados.

## 1. Conferir as ferramentas

No PowerShell:

```powershell
python --version
git --version
uv --version
docker compose version
```

Usar Python 3.12 ou superior, uv e Docker com suporte a Compose. O Docker precisa estar em execução para subir a aplicação.

Instalação oficial do uv: https://docs.astral.sh/uv/getting-started/installation/

## 2. Criar uma branch de implementação

Partir da base atualizada do repositório e criar uma branch para a primeira entrega:

```powershell
git switch -c feat/base-contas
```

## 3. Inicializar dependências e projeto

Executar na raiz do repositório, depois de instalar uv:

```powershell
uv init --bare --python 3.12
uv add "django>=5.2,<5.3"
uv add --dev coverage ruff pre-commit pip-audit conventional-pre-commit
uv run django-admin startproject config .
uv run python manage.py startapp accounts
uv run python manage.py startapp catalog
uv run python manage.py startapp loans
```

Versionar pyproject.toml e uv.lock gerados pelo uv. Não inventar um lockfile nem manter requirements.txt manualmente.

Estrutura inicial proposta: config para configurações e URLs principais; accounts para autenticação; catalog para livros; loans para empréstimos.

## 4. Definir autenticação antes da primeira migration

- Criar um modelo User próprio em accounts, com e-mail único para autenticação.
- Declarar AUTH_USER_MODEL nas configurações e ativar o app.
- Definir os papéis leitor e bibliotecário sem confundi-los com acesso ao Django Admin.
- Cadastro público cria somente leitor.
- Definir telas e URLs de cadastro, login e logout usando a validação e o hash de senhas do Django.
- Gerar e aplicar migrations somente depois de definir o modelo de usuário.

## 5. Validar H1

Separar testes unitários e de integração. Verificar cadastro válido, autenticação por e-mail, armazenamento do hash da senha, rejeição de e-mail duplicado e de senha incorreta. Conferir a resposta e o estado persistido.

## 6. Preparar as verificações do projeto

Configurar pre-commit, cobertura e pipeline conforme a especificação. Depois de integrar os arquivos necessários, cada integrante instala os hooks e executa as verificações:

```powershell
uv run pre-commit install --install-hooks
uv run pre-commit run --all-files
uv run python manage.py check
uv run python manage.py makemigrations --check
uv run python manage.py test --shuffle
uv run coverage run manage.py test
uv run coverage report
```

Esses comandos dependem da implementação e da configuração correspondentes. O pipeline precisa validar as mensagens dos commits recebidos no push ou pull request; somente pre-commit run --all-files não faz essa validação.

## 7. Conferir a primeira entrega executável

- Dependências instaladas por uv sync com uv.lock versionado.
- Modelo de usuário e primeira migration corretos.
- H1 funcionando com testes unitários e de integração.
- Configuração de qualidade passando, com cobertura conforme a especificação.
- Docker Compose validado em clone limpo, com dados e contas de demonstração documentados quando integrados.
- README atualizado com o que foi efetivamente implementado e verificado.
- Commits convencionais e assinados, conferindo o selo Verified no GitHub.
