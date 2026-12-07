from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.utils.formats import date_format
from django.views.decorators.http import require_POST

from loans.models import Loan
from loans.permissions import reader_required
from loans.services.renewals import renew_loan


@reader_required
def my_loans(request):
    loans = (
        Loan.objects.filter(reader=request.user)
        .select_related("book")
        .order_by("-loaned_at", "-pk")
    )
    return render(request, "loans/my_loans.html", {"loans": loans})


@reader_required
@require_POST
def renew(request, pk):
    try:
        loan = renew_loan(loan_id=pk, reader=request.user)
    except ValidationError as error:
        messages.error(request, " ".join(error.messages))
    else:
        messages.success(
            request,
            "Empréstimo renovado. Novo prazo: "
            f"{date_format(loan.due_date, 'SHORT_DATE_FORMAT')}.",
        )
    return redirect("loans:my_loans")
