from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


def default_due_date():
    return timezone.localdate() + timedelta(days=14)


class Loan(models.Model):
    book = models.ForeignKey(
        "catalog.Book",
        on_delete=models.PROTECT,
        related_name="loans",
        verbose_name="livro",
    )
    reader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="loans",
        verbose_name="leitor",
    )
    loaned_at = models.DateField("emprestado em", default=timezone.localdate)
    due_date = models.DateField("prazo de devolução", default=default_due_date)
    returned_at = models.DateField("devolvido em", null=True, blank=True)
    renewed = models.BooleanField("já renovado", default=False)

    class Meta:
        verbose_name = "empréstimo"
        verbose_name_plural = "empréstimos"
        ordering = ["due_date", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(due_date__gte=models.F("loaned_at")),
                name="loans_due_not_before_borrowing",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(returned_at__isnull=True)
                    | models.Q(returned_at__gte=models.F("loaned_at"))
                ),
                name="loans_return_not_before_borrowing",
            ),
        ]

    def __str__(self):
        return f"{self.book.title} -> {self.reader.name}"

    @property
    def is_returned(self):
        return self.returned_at is not None

    def is_overdue(self, reference_date=None):
        today = reference_date or timezone.localdate()
        return not self.is_returned and self.due_date < today

    def days_overdue(self, reference_date=None):
        if not self.is_overdue(reference_date=reference_date):
            return 0
        today = reference_date or timezone.localdate()
        return (today - self.due_date).days

    def renewal_block_reason(self, today=None):
        today = timezone.localdate() if today is None else today
        if self.returned_at is not None:
            return "Este empréstimo já foi devolvido."
        if self.due_date < today:
            return "Empréstimos em atraso não podem ser renovados."
        if self.renewed:
            return "Este empréstimo já foi renovado uma vez."
        return ""

    @property
    def can_renew(self):
        return not self.renewal_block_reason()
