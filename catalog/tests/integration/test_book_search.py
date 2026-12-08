from django.test import TestCase

from accounts.models import User
from catalog.models import Book
from loans.models import Loan


class BookSearchIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.reader = User.objects.create_user(
            email="leitor@example.com",
            password="SenhaForte123!",
            name="Leitor Teste",
        )
        cls.book = Book.objects.create(
            title="O Cortiço", author="Aluísio Azevedo", total_copies=2
        )

    def test_anonimo_redirecionado_para_login(self):
        response = self.client.get("/livros/", {"q": "cortiço"})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/contas/entrar/", response["Location"])

    def test_leitor_ve_disponibilidade_descontando_emprestimo_aberto(self):
        self.client.force_login(self.reader)
        from datetime import timedelta

        from django.utils import timezone

        Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=timezone.localdate(),
            due_date=timezone.localdate() + timedelta(days=14),
        )
        response = self.client.get("/livros/", {"q": "Cortiço"})
        self.assertContains(response, "O Cortiço")
        self.assertContains(response, "1 de 2")

    def test_busca_sem_resultado_mostra_mensagem(self):
        self.client.force_login(self.reader)
        response = self.client.get("/livros/", {"q": "Título Inexistente"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Nenhum livro encontrado")
        self.assertNotContains(response, "O Cortiço")
