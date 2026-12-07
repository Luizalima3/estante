from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.models import User
from catalog.models import Book
from loans.models import Loan


class BookModelUnitTests(TestCase):
    def test_str_exibe_titulo_e_autor(self):
        book = Book(title="Dom Casmurro", author="Machado de Assis", total_copies=2)
        self.assertEqual(str(book), "Dom Casmurro — Machado de Assis")

    def test_rejeita_quantidade_total_menor_que_um(self):
        book = Book(title="Livro Inválido", author="Autor", total_copies=0)
        with self.assertRaises(ValidationError):
            book.full_clean()

    def test_disponibilidade_desconta_somente_emprestimos_em_aberto(self):
        book = Book.objects.create(
            title="Vidas Secas",
            author="Graciliano Ramos",
            total_copies=2,
        )
        reader = User.objects.create_user(
            email="leitor@example.com",
            password="SenhaForte123!",
            name="Leitor",
        )
        hoje = date(2026, 12, 7)

        Loan.objects.create(
            book=book,
            reader=reader,
            loaned_at=hoje,
            due_date=hoje + timedelta(days=14),
        )
        Loan.objects.create(
            book=book,
            reader=reader,
            loaned_at=hoje - timedelta(days=10),
            due_date=hoje + timedelta(days=4),
            returned_at=hoje - timedelta(days=2),
        )

        self.assertEqual(book.open_loans_count, 1)
        self.assertEqual(book.available_copies, 1)
