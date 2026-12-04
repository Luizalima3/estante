# Plano técnico de H1

## Entrega

Preparar a base Django 5.2 com SQLite e templates e implementar cadastro de leitor, login por e-mail e logout. Os papéis são leitor e bibliotecário; o formulário público não aceita promoção de privilégios.

## Decisões

- Definir um usuário próprio antes das primeiras migrations, usando o e-mail como identificador.
- Normalizar o e-mail e impor unicidade sem distinção entre maiúsculas e minúsculas também no banco.
- Usar criação e autenticação de senhas do Django, sessões e proteção CSRF.
- Usar as views de login/logout do Django e logout somente por POST.
- Manter a senha fora das respostas e permitir redirecionamentos de login apenas conforme a validação do Django.

## Validação prevista

- Unitários: criação de contas, normalização do e-mail, padrões de privilégio e validação de superusuário.
- Integração: cadastro, autenticação, duplicidade, senha inválida, promoção por POST adulterado, conta inativa, logout e CSRF.
- Conferir migrations, executar o runner padrão com --shuffle e medir cobertura.

## Limitação inicial

A rede local não resolve os endereços necessários para instalar Django e uv. Preparar código e testes e verificar a sintaxe é possível; executar Django e gerar uv.lock depende de disponibilizar as dependências. Não declarar a entrega validada antes dessas verificações.
