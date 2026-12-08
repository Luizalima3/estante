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
| H5 | Renovar empréstimo atrasado ou já renovado | loans/models.py (renewal_block_reason) e loans/services/renewals.py (renew_loan) |
| H7 | Emprestar livro sem exemplar disponível | loans/services/lending.py (create_loan) |
| H8 | Emprestar para leitor com 3 livros em aberto ou com atraso | loans/services/lending.py (get_reader_status e create_loan) |

## Tecnologia

Django 5.2 com templates Django (sem front-end separado), Python 3.12, SQLite, uv para dependências e Docker Compose para subir o sistema.

## Desenvolvimento

- [Roteiro inicial: base Django e cadastro](docs/INICIO_PROJETO.md).
- [Resultado da validação local de H1](docs/VALIDACAO_H1.md).
- [Validação de H4 e H5](docs/VALIDACAO_H4_H5.md).
- [Campos e regras dos modelos compartilhados](docs/CONTRATO_MODELOS.md).
- [Plano de integração das entregas](docs/PLANO_INTEGRACAO.md).
- [Validação da integração e compatibilidade do banco](docs/VALIDACAO_INTEGRACAO.md).
- [Esteira de qualidade e CI](docs/ESTEIRA_CI.md).
- [Plano de catálogo, layout e Docker](docs/PLANO_CATALOGO_LAYOUT_DOCKER.md).
- [Validação de catálogo, layout e Docker](docs/VALIDACAO_CATALOGO_DOCKER.md).
- [Registro de prompts relevantes](PROMPTS.md).
- [Orientações de desenvolvimento para assistentes](AGENTS.md).

## Status

H1–H10 implementadas e integradas: cadastro e login, busca no acervo por título ou autor, disponibilidade por exemplar, consulta e renovação dos próprios empréstimos, cadastro e edição de livros pelo bibliotecário, registro e devolução, consulta da situação do leitor e listagem de atrasados. A suíte integrada possui **113 testes** (36 unitários e 77 de integração), passando com --shuffle, e cobertura de **100%** (503 instruções, 0 não cobertas).

As migrations de contas, livros e empréstimos estão aplicadas, sem alterações de modelos sem migration. O uv.lock corresponde ao pyproject.toml, e Ruff check, Ruff format --check e os 6 hooks locais do pre-commit passaram nesta revisão.

O Docker Compose está configurado (porta 8000, migrations e seeds automáticos, banco em volume persistente), mas não foi executado nesta máquina: Docker não está instalado. A validação em clone limpo e a execução remota do GitHub Actions continuam pendentes, após push/PR. O que foi executado, os números obtidos e os bloqueios estão em [docs/VALIDACAO_CATALOGO_DOCKER.md](docs/VALIDACAO_CATALOGO_DOCKER.md); os resultados anteriores de cada entrega permanecem nos respectivos relatórios.

## Executar com Docker Compose

Em uma máquina limpa, com Docker instalado, na raiz do projeto:

```powershell
docker compose up
```

O comando constrói a imagem, aplica as migrations e carrega os dados de demonstração (`seed_estante` e `seed_reader_demo`, ambos idempotentes) automaticamente. Não é preciso criar `.env` nem executar nenhum passo manual.

- **Porta:** o sistema sobe em `http://localhost:8000` (porta 8000 do contêiner publicada na 8000 da máquina).
- **Banco:** SQLite gravado em volume persistente (`/app/data/db.sqlite3`), preservado entre execuções do Compose.
- **Segunda execução:** os seeds detectam os dados existentes e não duplicam contas, livros ou empréstimos.
- Para parar: `Ctrl+C`; para remover contêineres e rede preservando o banco: `docker compose down`.

As contas de demonstração estão listadas na seção "Dados e contas de demonstração".

## Executar e validar a aplicação

Com Python 3.12 ou superior e uv instalados, na raiz do projeto:

```powershell
uv sync --locked
uv lock --check
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check
uv run --locked python manage.py migrate
uv run --locked coverage run manage.py test --shuffle
uv run --locked coverage report
uv run --locked pre-commit run --all-files
uv run --locked python manage.py runserver
```

O comando uv sync --locked instala as versões já registradas no uv.lock. Ao alterar dependências com uv, incluir o lock atualizado no mesmo commit.

- Início: http://127.0.0.1:8000/
- Acervo e busca: http://127.0.0.1:8000/livros/ (ou `?q=termo`)
- Cadastrar livro (bibliotecário): http://127.0.0.1:8000/livros/novo/
- Cadastro: http://127.0.0.1:8000/contas/cadastro/
- Login: http://127.0.0.1:8000/contas/entrar/
- Meus empréstimos: http://127.0.0.1:8000/emprestimos/meus/
- Empréstimos do bibliotecário: http://127.0.0.1:8000/emprestimos/
- Registrar empréstimo: http://127.0.0.1:8000/emprestimos/novo/
- Atrasados: http://127.0.0.1:8000/emprestimos/atrasados/
- Logout: formulário de saída da navegação, enviado por POST.

O formulário público cria somente leitores. Os campos de papel e privilégios não fazem parte do formulário. As senhas usam o hash e a validação do Django; e-mails são normalizados e não podem se repetir, inclusive variando maiúsculas e minúsculas.

O endereço anterior /meus-emprestimos/ continua funcionando. Quem já executava H4/H5 deve atualizar a branch e executar migrate normalmente: a migration de compatibilidade converte borrowed_on/returned_on para loaned_at/returned_at, preservando os registros. Não é necessário apagar o banco ou as migrations.

## Dados e contas de demonstração

Depois de aplicar as migrations, carregar os dados com:

```powershell
uv run --locked python manage.py seed_reader_demo
```

| Papel | E-mail | Senha das contas criadas pelo comando |
| --- | --- | --- |
| Leitor | leitor@estante.test | EstanteDemo!2026 |
| Outro leitor | outroleitor@estante.test | EstanteDemo!2026 |
| Bibliotecário | bibliotecario@estante.test | EstanteDemo!2026 |

O comando cria cinco livros e cinco empréstimos: aberto, atrasado, já renovado, devolvido e um empréstimo do outro leitor. Ele não redefine as senhas, os papéis ou o estado dos empréstimos já existentes. Se uma conta de demonstração existir com papel incompatível, o comando interrompe e reverte as criações feitas nessa execução.

Entrar como leitor e abrir Meus empréstimos mostra somente os quatro registros desse leitor. A renovação acrescenta sete dias ao vencimento existente e é permitida uma única vez, inclusive no dia do vencimento. Repetir a solicitação, tentar renovar empréstimo atrasado ou devolvido e enviar pedido sem permissão não modifica o empréstimo. A navegação separa as operações de leitor e bibliotecário, com autorização no servidor.

Para demonstrar busca, disponibilidade e cadastro, entrar com qualquer uma das contas e abrir /livros/: o campo Buscar filtra por trecho do título ou do autor, e cada linha mostra "disponíveis X de Y" calculado a partir dos empréstimos em aberto. O bibliotecário também vê "Cadastrar livro" na navegação e "Editar" no acervo; informar zero exemplares é recusado sem salvar. Usuários anônimos são redirecionados para o login e leitores não alteram o acervo.

Para demonstrar também registro, devolução, disponibilidade e as três recusas, usar:

```powershell
uv run --locked python manage.py seed_estante
```

| Papel/cenário | E-mail | Senha inicial |
| --- | --- | --- |
| Bibliotecário | bibliotecario@estante.local | Estante123! |
| Renovação permitida e já utilizada | ana@estante.local | Estante123! |
| Leitor em atraso | bruno@estante.local | Estante123! |
| Limite de três empréstimos | carla@estante.local | Estante123! |
| Histórico e maior atraso | diego@estante.local | Estante123! |
| Leitor disponível para novo empréstimo | elena@estante.local | Estante123! |

Em banco vazio, seed_estante cria seis contas, sete livros e oito empréstimos. Reexecutá-lo preserva senhas e empréstimos existentes, inclusive os que foram renovados ou devolvidos. Os dois comandos de demonstração usam contas diferentes e podem coexistir; não é preciso executá-los para usar contas reais.

As contas de demonstração devem ser usadas em ambiente local de avaliação.

A configuração padrão é apenas para desenvolvimento local. O .env.example lista as variáveis aceitas; o Django não carrega esse arquivo automaticamente. Para usar uma cópia .env pelo uv, executar uv run --env-file .env python manage.py runserver. Não reutilizar a chave de desenvolvimento em uma publicação.
