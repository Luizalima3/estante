# Base compartilhada de livros e empréstimos

Esta base foi criada para viabilizar H4 e H5 enquanto os modelos ainda não existiam no repositório. Reutilizar os mesmos modelos nas próximas funcionalidades, preservando os dados e gerando migrations quando houver alterações.

## catalog.Book

| Campo | Tipo | Regra |
| --- | --- | --- |
| title | Texto até 200 caracteres | Obrigatório |
| author | Texto até 150 caracteres | Obrigatório |
| total_copies | Inteiro positivo | Padrão 1; mínimo 1, inclusive no banco |

O relacionamento book.loans acessa o histórico de empréstimos do livro. A disponibilidade será calculada como total_copies menos os empréstimos cujo returned_on é nulo; não criar um contador separado.

## loans.Loan

| Campo | Tipo | Regra |
| --- | --- | --- |
| book | FK para Book | PROTECT; related_name=loans |
| reader | FK para AUTH_USER_MODEL | PROTECT; related_name=loans |
| borrowed_on | Data | Padrão: data local atual |
| due_date | Data | Padrão: data local atual + 14 dias |
| returned_on | Data opcional | Nulo enquanto o empréstimo estiver aberto |
| renewed | Booleano | Padrão falso; verdadeiro depois da única renovação |

Ao cadastrar um empréstimo retroativo, informar borrowed_on e due_date de acordo com as datas reais. O banco impede vencimento ou devolução anterior à data do empréstimo. O filtro limit_choices_to do leitor auxilia os formulários; a operação de cadastro futura também deve validar o papel no servidor.

## Estados e renovação

- Loan.is_overdue só é verdadeiro para empréstimo aberto cujo prazo já passou.
- Loan.renewal_block_reason(today=None) informa a recusa de renovação por devolução, atraso ou renovação já utilizada.
- Loan.can_renew permite apresentar a ação na tela. O servidor confere novamente as regras.
- renew_loan(loan_id=..., reader=...) exige leitor ativo e dono do empréstimo. Usa atualização condicional dos campos para impedir que pedidos repetidos ou alterações concorrentes estendam novamente o prazo.
- Renovar no dia do vencimento é permitido; acrescentar sete dias ao vencimento existente.

## Próximas operações

O registro de empréstimo deverá conferir disponibilidade, limite de três livros e atrasos antes de criar Loan. A devolução deverá preencher returned_on. As telas dessas operações, a busca no acervo e a lista geral de atrasados ainda não estão implementadas nesta base.
