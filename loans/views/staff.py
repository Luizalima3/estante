from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import FormView, TemplateView

from accounts.models import User
from loans.forms import LoanCreateForm
from loans.models import Loan
from loans.services.lending import (
    LoanRuleError,
    create_loan,
    get_reader_status,
    list_overdue_loans,
    return_loan,
)


class LibrarianRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role != User.Role.LIBRARIAN:
            return HttpResponseForbidden("Acesso restrito a bibliotecários.")
        return super().dispatch(request, *args, **kwargs)


class StaffLoanListView(LibrarianRequiredMixin, TemplateView):
    template_name = "loans/staff_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        open_loans = list(
            Loan.objects.select_related("book", "reader")
            .filter(returned_at__isnull=True)
            .order_by("due_date", "id")
        )
        overdue_total = 0
        for loan in open_loans:
            loan.overdue_days = loan.days_overdue(reference_date=today)
            if loan.overdue_days > 0:
                overdue_total += 1
        returned_loans = list(
            Loan.objects.select_related("book", "reader")
            .filter(returned_at__isnull=False)
            .order_by("-returned_at", "-id")[:20]
        )
        context["open_loans"] = open_loans
        context["returned_loans"] = returned_loans
        context["overdue_total"] = overdue_total
        return context


class StaffLoanCreateView(LibrarianRequiredMixin, FormView):
    template_name = "loans/staff_create.html"
    form_class = LoanCreateForm
    success_url = reverse_lazy("loans:staff_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        readers = User.objects.filter(
            role=User.Role.READER,
            is_active=True,
        ).order_by("name", "email")
        context["reader_statuses"] = [
            {
                "reader": reader,
                **get_reader_status(reader, reference_date=today),
            }
            for reader in readers
        ]
        return context

    def form_valid(self, form):
        try:
            loan = create_loan(
                book=form.cleaned_data["book"],
                reader=form.cleaned_data["reader"],
            )
        except LoanRuleError as exc:
            form.add_error(None, str(exc))
            return self.form_invalid(form)

        due_label = loan.due_date.strftime("%d/%m/%Y")
        messages.success(
            self.request,
            f"Empréstimo registrado: {loan.book.title} para {loan.reader.name} "
            f"(devolução até {due_label}).",
        )
        return redirect(self.success_url)


class StaffLoanReturnView(LibrarianRequiredMixin, View):
    def post(self, request, pk):
        loan = get_object_or_404(
            Loan.objects.select_related("book", "reader"),
            pk=pk,
        )
        try:
            return_loan(loan=loan)
        except LoanRuleError as exc:
            messages.error(request, str(exc))
        else:
            messages.success(
                request,
                f"Devolução registrada: {loan.book.title} ({loan.reader.name}).",
            )

        if request.POST.get("next") == "overdue":
            return redirect("loans:staff_overdue")
        return redirect("loans:staff_list")


class StaffOverdueLoanListView(LibrarianRequiredMixin, TemplateView):
    template_name = "loans/staff_overdue.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["overdue_loans"] = list_overdue_loans()
        return context
