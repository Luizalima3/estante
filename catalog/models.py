from django.core.validators import MinValueValidator
from django.db import models


class Book(models.Model):
    title = models.CharField("título", max_length=200)
    author = models.CharField("autor", max_length=150)
    total_copies = models.PositiveIntegerField(
        "total de exemplares", default=1, validators=[MinValueValidator(1)]
    )

    class Meta:
        verbose_name = "livro"
        verbose_name_plural = "livros"
        ordering = ["title", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_copies__gte=1),
                name="catalog_book_at_least_one_copy",
            )
        ]

    def __str__(self):
        return self.title
