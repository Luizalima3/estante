# Plano técnico de empréstimos, devoluções, atrasados e dados iniciais (H7–H10)

## Entrega

Implementar o fluxo completo do bibliotecário para empréstimos, devoluções e lista de atrasados (H7, H8, H9 e H10), o contrato compartilhado dos modelos `catalog.Book` e `loans.Loan`, e o comando idempotente `seed_estante` com contas de demonstração por papel e cenários prontos para reproduzir as três recusas (H5, H7 e H8).

## Decisões de arquitetura (alinhadas ao contrato da equipe)

- **`catalog.Book` (`catalog/models.py`):** campos `title`, `author` e `total_copies` (`MinValueValidator(1)` + `CheckConstraint` no banco). A disponibilidade (`available_copies`) é calculada dinamicamente como `total_copies` menos os empréstimos em aberto (`returned_at__isnull=True`), sem armazenar contador separado.
- **`loans.Loan` (`loans/models.py`):** campos `book`, `reader`, `loaned_at`, `due_date`, `returned_at` (opcional) e `renewed` (`BooleanField`, padrão `False`), preparando o modelo para a integração de H4 e H5 (`loans/services/renewals.py` e `loans/views/reader.py`).
- **Regras de negócio em `loans/services/lending.py`:**
  - `create_loan`: valida leitor ativo com papel `reader`, estoque disponível (recusa H7), ausência de atrasos e limite máximo de 3 empréstimos em aberto (recusa H8), criando empréstimo com vencimento em 14 dias dentro de `transaction.atomic()`.
  - `return_loan`: registra `returned_at` e recusa segunda devolução sem alterar novamente o estado do banco (H9).
  - `list_overdue_loans`: filtra empréstimos em aberto com `due_date < hoje` e ordena por `due_date` crescente (do maior atraso para o menor — H10).
- **Views e autorização em `loans/views/staff.py`:** protegidas por `LibrarianRequiredMixin` (anônimo redireciona para login; leitor recebe HTTP 403 sem alterar o banco). Operações de criação e devolução exigem `POST` com proteção CSRF.
- **Dados iniciais em `loans/management/commands/seed_estante.py`:** comando idempotente com 1 bibliotecário, 5 leitores, 7 livros e 8 empréstimos cobrindo listagem, busca por autor, ordenação de atrasos e cenários ao vivo das três recusas (H5, H7 e H8).
