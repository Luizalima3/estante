from django import forms

from catalog.models import Book


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "total_copies"]
        labels = {
            "title": "Título",
            "author": "Autor",
            "total_copies": "Quantidade de exemplares",
        }
        help_texts = {
            "total_copies": "Informe pelo menos 1 exemplar.",
        }
        widgets = {
            "total_copies": forms.NumberInput(attrs={"min": 1}),
        }
