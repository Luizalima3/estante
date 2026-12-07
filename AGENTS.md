# Estante: orientações de desenvolvimento

## Escopo

- Seguir a proposta aprovada e as dez histórias do README.
- Usar Django 5.2, Python 3.12 ou superior, templates Django, SQLite e uv.
- Não adicionar front-end separado, API ou novas funcionalidades sem necessidade do escopo aprovado.
- O roteiro técnico inicial está em docs/INICIO_PROJETO.md.
- H1, H4 e H5 foram validadas localmente; consultar docs/VALIDACAO_H1.md e docs/VALIDACAO_H4_H5.md. Comandos previstos para etapas futuras não são evidência de execução.
- A integração com H7–H10 e a esteira está registrada em docs/VALIDACAO_INTEGRACAO.md. Esse relatório distingue as verificações locais da execução completa ainda pendente dos hooks nesta revisão.
- Reutilizar catalog.Book e loans.Loan conforme docs/CONTRATO_MODELOS.md; não criar modelos paralelos para as próximas histórias.

## Trabalho compartilhado

- Cada integrante implementa e testa suas funcionalidades, revisa as mudanças dos colegas e atualiza a documentação da sua entrega.
- Alinhar alterações nos modelos e no pyproject.toml para evitar conflitos.

## Regras e testes

- Cadastro público cria somente leitores. Autorização é conferida no servidor.
- Empréstimo dura 14 dias. Renovação acrescenta 7 dias e só pode ocorrer uma vez, antes do atraso.
- Recusar empréstimo sem exemplar ou para leitor com 3 empréstimos em aberto ou algum atraso.
- Calcular disponibilidade a partir de exemplares totais e empréstimos em aberto.
- Usar o runner do Django, com testes unitários e de integração separados; não usar pytest.
- Cobrir caminhos permitidos e recusados, conferindo também o estado do banco em testes de autorização.
- A suíte deve passar com --shuffle, sem testes pulados e sem depender do banco de desenvolvimento.
- Configurar cobertura acima de 95%, com fail_under = 95 e as exclusões da especificação.

## Dependências e validação

- Declarar dependências no pyproject.toml e versionar uv.lock gerado pelo uv.
- Não inventar lockfiles, resultados de testes ou evidências de execução.
- Preparar docker compose up para funcionar em clone limpo, com dados e contas de demonstração documentados.
- Documentar exatamente o que foi verificado e os bloqueios encontrados.
- Verificações do projeto: Ruff, pip-audit, Conventional Commits, django check, migrations e cobertura.
- No GitHub, validar também as mensagens de todos os commits do intervalo de push/PR.

## Histórico e uso de IA

- Mensagens de commit seguem Conventional Commits; commits são assinados por quem realizou a entrega.
- Não atribuir contribuições a colegas, simular datas anteriores ou alterar o histórico para fabricar participação.
- Guardar planos efetivamente usados em docs/ e registrar prompts relevantes e seus resultados em PROMPTS.md.
- Versionar estas instruções e outras configurações de IA utilizadas. Nunca versionar segredos ou chaves privadas.
