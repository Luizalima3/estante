from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404
from django.utils import timezone

from accounts.models import User
from loans.models import Loan


def renew_loan(*, loan_id, reader):
    """Renova uma única vez, sem sobrescrever uma alteração concorrente."""
    if (
        not reader.is_authenticated
        or not reader.is_active
        or reader.role != User.Role.READER
    ):
        raise PermissionDenied("Somente leitores ativos podem renovar empréstimos.")

    loan = get_object_or_404(
        Loan.objects.select_related("book"), pk=loan_id, reader=reader
    )
    today = timezone.localdate()
    reason = loan.renewal_block_reason(today=today)
    if reason:
        raise ValidationError(reason)

    new_due_date = loan.due_date + timedelta(days=7)
    updated = Loan.objects.filter(
        pk=loan.pk,
        reader=reader,
        returned_on__isnull=True,
        renewed=False,
        due_date=loan.due_date,
        due_date__gte=today,
    ).update(due_date=new_due_date, renewed=True)
    if updated != 1:
        raise ValidationError(
            "Este empréstimo foi alterado. Atualize a página e confira a situação."
        )
    loan.refresh_from_db()
    return loan
