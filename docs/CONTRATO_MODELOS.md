# Base compartilhada de livros e empréstimos

H4/H5 e H7–H10 usam os mesmos modelos. A integração adota os nomes de campos da entrega de bibliotecário; não criar modelos paralelos.

## catalog.Book

| Campo | Tipo | Regra |
| --- | --- | --- |
| title | Texto até 200 caracteres | Obrigatório |
| author | Texto até 150 caracteres | Obrigatório |
| total_copies | Inteiro positivo | Padrão 1; mínimo 1, inclusive no banco |

O relacionamento book.loans acessa o histórico. open_loans_count conta empréstimos com returned_at nulo; available_copies calcula total menos abertos, limitado a zero. Não há contador persistido de disponibilidade.

## loans.Loan

| Campo | Tipo | Regra |
| --- | --- | --- |
| book | FK para Book | PROTECT; related_name=loans |
| reader | FK para AUTH_USER_MODEL | PROTECT; related_name=loans |
| loaned_at | Data | Padrão: data local atual |
| due_date | Data | Padrão: data local atual + 14 dias |
| returned_at | Data opcional | Nulo enquanto o empréstimo estiver aberto |
| renewed | Booleano | Padrão falso; verdadeiro depois da única renovação |

Ao cadastrar um empréstimo retroativo, informar loaned_at e due_date conforme as datas reais. O banco impede vencimento ou devolução anterior ao empréstimo. O serviço de cadastro valida o papel de leitor.

## Estados e renovação

- Loan.is_returned é uma propriedade. Loan.is_overdue(reference_date=None) e Loan.days_overdue(reference_date=None) são métodos; templates Django podem acessá-los sem argumentos.
- Loan.renewal_block_reason(today=None) informa a recusa de renovação por devolução, atraso ou renovação já utilizada.
- Loan.can_renew permite apresentar a ação na tela. O servidor confere novamente as regras.
- renew_loan(loan_id=..., reader=...) exige leitor ativo e dono do empréstimo. Usa atualização condicional dos campos para impedir que pedidos repetidos ou alterações concorrentes estendam novamente o prazo.
- Renovar no dia do vencimento é permitido; acrescentar sete dias ao vencimento existente.

## Registro, devolução e atrasados

create_loan confere disponibilidade, limite de três livros e atrasos antes de criar Loan por 14 dias. return_loan preenche returned_at e recusa devolução repetida. list_overdue_loans ordena do maior atraso para o menor. As views conferem o papel de bibliotecário; as telas de leitor continuam restritas ao dono dos empréstimos.

## Bancos da versão anterior de H4/H5

A migration loans.0002_legacy_reader_columns renomeia borrowed_on para loaned_at e returned_on para returned_at quando necessário. Em banco novo, os campos já existem com o nome final e a conversão não altera nada. A migration seguinte ajusta os campos e constraints. Executar migrate; não apagar o banco. O histórico inicial canônico segue a entrega de bibliotecário, e os commits originais de ambas as implementações permanecem no Git.
