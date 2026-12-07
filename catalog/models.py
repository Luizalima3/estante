from django.core.validators import MinValueValidator
from django.db import models


class Book(models.Model):
    title = models.CharField("título", max_length=200)
    author = models.CharField("autor", max_length=150)
    total_copies = models.PositiveIntegerField(
        "total de exemplares",
        default=1,
        validators=[MinValueValidator(1)],
    )

    class Meta:
        verbose_name = "livro"
        verbose_name_plural = "livros"
        ordering = ["title", "author", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_copies__gte=1),
                name="catalog_book_total_copies_gte_1",
            )
        ]

    def __str__(self):
        return f"{self.title} — {self.author}"

    @property
    def open_loans_count(self):
        return self.loans.filter(returned_at__isnull=True).count()

    @property
    def available_copies(self):
        return max(0, self.total_copies - self.open_loans_count)
