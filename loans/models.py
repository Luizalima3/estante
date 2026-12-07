from django.conf import settings
from django.db import models
from django.utils import timezone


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
    loaned_at = models.DateField("data do empréstimo", default=timezone.localdate)
    due_date = models.DateField("data de devolução prevista")
    returned_at = models.DateField("data de devolução", null=True, blank=True)
    renewed = models.BooleanField("renovado", default=False)

    class Meta:
        verbose_name = "empréstimo"
        verbose_name_plural = "empréstimos"
        ordering = ["due_date", "id"]

    def __str__(self):
        return f"{self.book.title} -> {self.reader.name}"

    @property
    def is_returned(self):
        return self.returned_at is not None

    def is_overdue(self, reference_date=None):
        if self.is_returned:
            return False
        today = reference_date or timezone.localdate()
        return self.due_date < today

    def days_overdue(self, reference_date=None):
        if not self.is_overdue(reference_date=reference_date):
            return 0
        today = reference_date or timezone.localdate()
        return (today - self.due_date).days
