# Plano técnico de H4 e H5

## Escopo

Implementar a consulta dos próprios empréstimos e a renovação por mais sete dias. A H1 já está integrada. Como nenhum modelo de livro ou empréstimo está publicado e os colegas ainda não os iniciaram, foi autorizada a preparação da base mínima compartilhada.

## Estrutura

- catalog.Book: título, autor e total de exemplares, sem telas de cadastro ou busca nesta entrega.
- loans.Loan: livro, leitor, datas de empréstimo, vencimento e devolução, e indicador de renovação.
- loans/views/reader.py: listagem restrita ao leitor e renovação via POST com CSRF.
- loans/services/renewals.py: autorização, regras de renovação e atualização condicional do estado.

O vencimento padrão é de 14 dias. Uma renovação acrescenta 7 dias ao vencimento existente, inclusive quando o pedido é feito antes dessa data. É permitido renovar no próprio dia do vencimento. Empréstimos atrasados, devolvidos ou já renovados são recusados. Pedidos duplicados não podem acrescentar mais sete dias.

## Autorização

Somente leitores ativos autenticados acessam estes fluxos. A listagem ignora parâmetros que tentem selecionar outro usuário. O serviço também confere o papel e o dono; o ID de um empréstimo alheio recebe 404 e não modifica dados.

## Verificação

- Testes unitários das datas, estados e recusas.
- Integração por HTTP com dois leitores e um bibliotecário, conferindo resposta e banco.
- GET não renova; POST sem CSRF é bloqueado.
- Repetição de POST, alteração concorrente, devolução e tentativa de renovação alheia.
- Migrations geradas pelo Django, suíte com --shuffle, cobertura acima de 95% e Ruff.

## Integração futura

As operações de empréstimo, devolução, disponibilidade e bloqueio de novos empréstimos continuam para as próximas entregas. Os campos e os relacionamentos da base ficam documentados para reutilização; não há divisão por integrante no repositório.
