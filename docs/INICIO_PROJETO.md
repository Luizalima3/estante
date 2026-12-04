# Estante - roteiro inicial de desenvolvimento

Objetivo: instalar e validar a base preparada de H1, com cadastro de leitor, autenticação por e-mail e logout. O código e os testes estão preparados; os comandos previstos ainda precisam ser executados com as dependências disponíveis.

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

## 3. Instalar dependências e executar o projeto

Executar na raiz do repositório, depois de instalar uv:

```powershell
uv lock
uv sync --locked
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check
uv run --locked python manage.py migrate
uv run --locked python manage.py runserver
```

O pyproject.toml está preparado. Gerar o uv.lock real com o uv, conferir as versões resolvidas e versionar o arquivo. Ele ainda não foi gerado porque a rede do ambiente bloqueou a instalação das ferramentas. Não manter requirements.txt manualmente.

Estrutura implementada: config para configurações e URLs principais e accounts para autenticação. Catálogo e empréstimos ficam para as próximas etapas. A aplicação deve abrir em http://127.0.0.1:8000/; cadastro e login estão em /contas/cadastro/ e /contas/entrar/.

## 4. Conferir a autenticação e a migration inicial

- Foi definido User em accounts, usando e-mail como identificador e normalização de maiúsculas e minúsculas.
- AUTH_USER_MODEL já aponta para accounts.User.
- Os papéis leitor e bibliotecário são separados das flags de acesso administrativo.
- O cadastro público aceita nome, e-mail e senha e cria somente leitor.
- Login e logout usam as views do Django; logout exige POST com CSRF.
- A migration inicial foi preparada junto do modelo e ainda precisa ser conferida por makemigrations --check e aplicada em banco novo. Não foi declarada como gerada ou validada pelo Django neste ambiente.

## 5. Validar H1

Foram escritos 28 métodos de teste, separados em accounts/tests/unit/ e accounts/tests/integration/. Cobrem contas, senhas, cadastro, duplicidade inclusive concorrente, login, conta inativa, tentativa de promoção de privilégios, redirecionamento externo, logout e CSRF. Ainda não foram executados; não há percentual de cobertura medido.

```powershell
uv run --locked python manage.py test --shuffle
uv run --locked coverage run manage.py test
uv run --locked coverage report
```

## 6. Preparar as verificações do projeto

As opções de cobertura foram preparadas no pyproject.toml. Pre-commit e pipeline ainda estão pendentes. Adicionar as ferramentas correspondentes ao grupo dev com uv e configurar os arquivos conforme a especificação; depois cada integrante instala os hooks e executa as verificações:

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
