from django import forms

from accounts.models import User
from catalog.models import Book


class BookChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return (
            f"{obj.title} — {obj.author} "
            f"({obj.available_copies}/{obj.total_copies} disponíveis)"
        )


class ReaderChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.name} ({obj.email})"


class LoanCreateForm(forms.Form):
    book = BookChoiceField(
        label="Livro",
        queryset=Book.objects.all(),
        empty_label="Selecione um livro",
    )
    reader = ReaderChoiceField(
        label="Leitor",
        queryset=User.objects.filter(
            role=User.Role.READER,
            is_active=True,
        ).order_by("name", "email"),
        empty_label="Selecione um leitor",
    )
