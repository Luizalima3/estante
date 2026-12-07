from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from accounts.models import User
from catalog.models import Book
from loans.models import Loan

LOAN_DURATION_DAYS = 14
MAX_OPEN_LOANS = 3


class LoanRuleError(Exception):
    """Erro de regra de negócio para operações de empréstimo e devolução."""


def get_reader_status(reader, *, reference_date=None):
    today = reference_date or timezone.localdate()
    open_loans = Loan.objects.filter(reader=reader, returned_at__isnull=True)
    open_count = open_loans.count()
    overdue_count = open_loans.filter(due_date__lt=today).count()
    has_overdue = overdue_count > 0
    reached_limit = open_count >= MAX_OPEN_LOANS
    is_valid_reader = reader.is_active and reader.role == User.Role.READER
    return {
        "open_count": open_count,
        "overdue_count": overdue_count,
        "has_overdue": has_overdue,
        "reached_limit": reached_limit,
        "can_borrow": is_valid_reader and not has_overdue and not reached_limit,
    }


def create_loan(*, book, reader, loan_date=None):
    today = loan_date or timezone.localdate()

    with transaction.atomic():
        current_book = Book.objects.get(pk=book.pk)
        current_reader = User.objects.get(pk=reader.pk)

        if not current_reader.is_active or current_reader.role != User.Role.READER:
            raise LoanRuleError("Somente leitores ativos podem receber empréstimos.")

        if current_book.available_copies <= 0:
            raise LoanRuleError(
                "Empréstimo recusado: não há exemplares disponíveis deste livro."
            )

        status = get_reader_status(current_reader, reference_date=today)
        if status["has_overdue"]:
            raise LoanRuleError(
                "Empréstimo recusado: o leitor possui empréstimo em atraso."
            )

        if status["reached_limit"]:
            raise LoanRuleError(
                "Empréstimo recusado: o leitor já possui 3 empréstimos em aberto."
            )

        return Loan.objects.create(
            book=current_book,
            reader=current_reader,
            loaned_at=today,
            due_date=today + timedelta(days=LOAN_DURATION_DAYS),
            renewed=False,
        )


def return_loan(*, loan, return_date=None):
    today = return_date or timezone.localdate()

    with transaction.atomic():
        current_loan = Loan.objects.get(pk=loan.pk)
        if current_loan.returned_at is not None:
            raise LoanRuleError("Este empréstimo já foi devolvido.")

        current_loan.returned_at = today
        current_loan.save(update_fields=["returned_at"])
        return current_loan


def list_overdue_loans(*, reference_date=None):
    today = reference_date or timezone.localdate()
    loans = list(
        Loan.objects.select_related("book", "reader")
        .filter(returned_at__isnull=True, due_date__lt=today)
        .order_by("due_date", "id")
    )
    for loan in loans:
        loan.overdue_days = loan.days_overdue(reference_date=today)
    return loans
