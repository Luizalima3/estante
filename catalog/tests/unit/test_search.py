from django.test import TestCase

from accounts.models import User
from catalog.models import Book


class BookSearchFilterUnitTests(TestCase):
    def setUp(self):
        self.client.force_login(self.user)

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="leitor@example.com",
            password="SenhaForte123!",
            name="Leitor",
        )
        Book.objects.create(
            title="Dom Casmurro", author="Machado de Assis", total_copies=2
        )
        Book.objects.create(
            title="Vidas Secas", author="Graciliano Ramos", total_copies=1
        )

    def test_filtra_por_trecho_do_titulo_sem_diferenciar_maiusculas(self):
        response = self.client.get("/livros/", {"q": "casmurro"})
        self.assertContains(response, "Dom Casmurro")
        self.assertNotContains(response, "Vidas Secas")

    def test_filtra_por_trecho_do_autor_sem_diferenciar_maiusculas(self):
        response = self.client.get("/livros/", {"q": "MACHADO"})
        self.assertContains(response, "Dom Casmurro")
        self.assertNotContains(response, "Vidas Secas")

    def test_busca_sem_termo_mostra_acervo_completo(self):
        response = self.client.get("/livros/")
        self.assertContains(response, "Dom Casmurro")
        self.assertContains(response, "Vidas Secas")
