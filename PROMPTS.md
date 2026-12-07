# Registro de prompts relevantes

Registrar a data, o integrante, o prompt que gerou conteúdo aproveitado e o resultado efetivo da revisão. Não transcrever conversas inteiras nem incluir credenciais.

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
