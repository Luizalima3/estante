from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from catalog.models import Book
from loans.models import Loan

VALID_DATA = {
    "title": "Senhora",
    "author": "José de Alencar",
    "total_copies": 3,
}


class BookAdminIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.librarian = User.objects.create_user(
            email="bibliotecario@example.com",
            password="SenhaForte123!",
            name="Bibliotecária",
            role=User.Role.LIBRARIAN,
        )
        cls.reader = User.objects.create_user(
            email="leitor@example.com",
            password="SenhaForte123!",
            name="Leitora",
        )
        cls.book = Book.objects.create(
            title="O Cortiço", author="Aluísio Azevedo", total_copies=2
        )

    def test_bibliotecario_cadastra_livro_com_quantidade_valida(self):
        self.client.force_login(self.librarian)
        response = self.client.post(reverse("catalog:book_create"), VALID_DATA)
        self.assertEqual(response.status_code, 302)
        book = Book.objects.filter(title="Senhora").first()
        self.assertIsNotNone(book)
        self.assertEqual(book.total_copies, 3)

    def test_quantidade_zero_eh_recusada_sem_salvar(self):
        self.client.force_login(self.librarian)
        before = Book.objects.count()
        response = self.client.post(
            reverse("catalog:book_create"),
            {
                "title": "Livro Recusado",
                "author": "Autor",
                "total_copies": 0,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Book.objects.filter(title="Livro Recusado").exists())
        self.assertEqual(Book.objects.count(), before)
        self.assertContains(response, "Quantidade de exemplares")

    def test_quantidade_negativa_eh_recusada_sem_salvar(self):
        self.client.force_login(self.librarian)
        before = Book.objects.count()
        response = self.client.post(
            reverse("catalog:book_create"),
            {
                "title": "Livro Recusado",
                "author": "Autor",
                "total_copies": -1,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Book.objects.count(), before)

    def test_leitor_nao_altera_acervo_e_banco_confere(self):
        self.client.force_login(self.reader)
        before = Book.objects.count()
        response = self.client.post(reverse("catalog:book_create"), VALID_DATA)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Book.objects.filter(title="Senhora").exists())
        self.assertEqual(Book.objects.count(), before)
        # Edição de livro existente também é recusada.
        response = self.client.post(
            reverse("catalog:book_edit", args=[self.book.pk]),
            {"title": "Alterado", "author": "X", "total_copies": 9},
        )
        self.assertEqual(response.status_code, 302)
        self.book.refresh_from_db()
        self.assertEqual(self.book.title, "O Cortiço")
        self.assertEqual(self.book.total_copies, 2)

    def test_anonimo_nao_altera_acervo_e_banco_confere(self):
        before = Book.objects.count()
        response = self.client.post(reverse("catalog:book_create"), VALID_DATA)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/contas/entrar/", response["Location"])
        self.assertEqual(Book.objects.count(), before)

    def test_edicao_mantem_dados_e_disponibilidade_coerentes(self):
        self.client.force_login(self.librarian)
        Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=timezone.localdate(),
            due_date=timezone.localdate() + timedelta(days=14),
        )
        response = self.client.post(
            reverse("catalog:book_edit", args=[self.book.pk]),
            {
                "title": "O Cortiço (edição comentada)",
                "author": "Aluísio Azevedo",
                "total_copies": 4,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.book.refresh_from_db()
        self.assertEqual(self.book.title, "O Cortiço (edição comentada)")
        self.assertEqual(self.book.total_copies, 4)
        # Disponibilidade segue calculada: 4 totais - 1 empréstimo em aberto.
        self.assertEqual(self.book.available_copies, 3)
        self.assertEqual(self.book.open_loans_count, 1)

    def test_operacao_de_cadastro_usa_post_com_csrf(self):
        self.client.force_login(self.librarian)
        response = self.client.get(reverse("catalog:book_create"))
        self.assertContains(response, "csrfmiddlewaretoken")
        response = self.client.get(reverse("catalog:book_edit", args=[self.book.pk]))
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_post_sem_csrf_token_eh_bloqueado(self):
        self.client.force_login(self.librarian)
        from django.test import Client

        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.librarian)
        before = Book.objects.count()
        response = csrf_client.post(reverse("catalog:book_create"), VALID_DATA)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Book.objects.count(), before)
