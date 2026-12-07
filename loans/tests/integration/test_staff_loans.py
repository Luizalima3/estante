from datetime import timedelta

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from catalog.models import Book
from loans.models import Loan


class StaffLoansIntegrationTests(TestCase):
    def setUp(self):
        self.password = "SenhaForte123!"
        self.librarian = User.objects.create_user(
            email="bibliotecario@example.com",
            password=self.password,
            name="Beatriz Bibliotecária",
            role=User.Role.LIBRARIAN,
        )
        self.reader = User.objects.create_user(
            email="leitor@example.com",
            password=self.password,
            name="Ana Leitora",
            role=User.Role.READER,
        )
        self.other_reader = User.objects.create_user(
            email="carlos@example.com",
            password=self.password,
            name="Carlos Leitor",
            role=User.Role.READER,
        )
        self.book = Book.objects.create(
            title="Dom Casmurro",
            author="Machado de Assis",
            total_copies=2,
        )
        self.single_book = Book.objects.create(
            title="Vidas Secas",
            author="Graciliano Ramos",
            total_copies=1,
        )

    def _login_as(self, user):
        logged_in = self.client.login(email=user.email, password=self.password)
        self.assertTrue(logged_in)

    def test_bibliotecario_registra_emprestimo_e_reduz_disponibilidade(self):
        self._login_as(self.librarian)
        today = timezone.localdate()

        get_response = self.client.get(reverse("loans:staff_create"))
        self.assertEqual(get_response.status_code, 200)
        self.assertContains(get_response, "Situação dos leitores")
        self.assertContains(get_response, "Ana Leitora")
        self.assertContains(get_response, "Regular")

        post_response = self.client.post(
            reverse("loans:staff_create"),
            {"book": self.book.pk, "reader": self.reader.pk},
            follow=True,
        )
        self.assertRedirects(post_response, reverse("loans:staff_list"))
        self.assertContains(post_response, "Empréstimo registrado")

        loan = Loan.objects.get(book=self.book, reader=self.reader)
        self.assertEqual(loan.due_date, today + timedelta(days=14))
        self.assertEqual(self.book.available_copies, 1)

    def test_recusa_h7_sem_exemplar_disponivel_mantem_banco_inalterado(self):
        self._login_as(self.librarian)
        today = timezone.localdate()
        Loan.objects.create(
            book=self.single_book,
            reader=self.other_reader,
            loaned_at=today,
            due_date=today + timedelta(days=14),
        )

        response = self.client.post(
            reverse("loans:staff_create"),
            {"book": self.single_book.pk, "reader": self.reader.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Empréstimo recusado: não há exemplares disponíveis deste livro.",
        )
        self.assertEqual(Loan.objects.count(), 1)
        self.assertEqual(self.single_book.available_copies, 0)

    def test_recusa_h8_leitor_com_tres_emprestimos_em_aberto_mantem_banco_inalterado(
        self,
    ):
        self._login_as(self.librarian)
        today = timezone.localdate()
        for i in range(3):
            extra_book = Book.objects.create(
                title=f"Obra {i}",
                author="Autor",
                total_copies=1,
            )
            Loan.objects.create(
                book=extra_book,
                reader=self.reader,
                loaned_at=today,
                due_date=today + timedelta(days=14),
            )

        get_response = self.client.get(reverse("loans:staff_create"))
        self.assertContains(get_response, "Limite atingido")

        response = self.client.post(
            reverse("loans:staff_create"),
            {"book": self.book.pk, "reader": self.reader.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Empréstimo recusado: o leitor já possui 3 empréstimos em aberto.",
        )
        self.assertEqual(Loan.objects.count(), 3)
        self.assertEqual(self.book.available_copies, 2)

    def test_recusa_h8_leitor_com_atraso_mantem_banco_inalterado(self):
        self._login_as(self.librarian)
        today = timezone.localdate()
        Loan.objects.create(
            book=self.single_book,
            reader=self.reader,
            loaned_at=today - timedelta(days=20),
            due_date=today - timedelta(days=6),
        )

        get_response = self.client.get(reverse("loans:staff_create"))
        self.assertContains(get_response, "Com atraso (1)")

        response = self.client.post(
            reverse("loans:staff_create"),
            {"book": self.book.pk, "reader": self.reader.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Empréstimo recusado: o leitor possui empréstimo em atraso.",
        )
        self.assertEqual(Loan.objects.count(), 1)
        self.assertEqual(self.book.available_copies, 2)

    def test_devolucao_h9_aumenta_disponibilidade_e_segunda_solicitacao_nao_altera(
        self,
    ):
        self._login_as(self.librarian)
        today = timezone.localdate()
        loan = Loan.objects.create(
            book=self.single_book,
            reader=self.reader,
            loaned_at=today - timedelta(days=4),
            due_date=today + timedelta(days=10),
        )
        self.assertEqual(self.single_book.available_copies, 0)

        get_attempt = self.client.get(reverse("loans:staff_return", args=[loan.pk]))
        self.assertEqual(get_attempt.status_code, 405)

        first_return = self.client.post(
            reverse("loans:staff_return", args=[loan.pk]),
            follow=True,
        )
        self.assertRedirects(first_return, reverse("loans:staff_list"))
        self.assertContains(first_return, "Devolução registrada")
        loan.refresh_from_db()
        self.assertEqual(loan.returned_at, today)
        self.assertEqual(self.single_book.available_copies, 1)

        # Altera data manualmente para garantir que a 2ª tentativa não sobrescreve
        earlier_date = today - timedelta(days=1)
        Loan.objects.filter(pk=loan.pk).update(returned_at=earlier_date)

        second_return = self.client.post(
            reverse("loans:staff_return", args=[loan.pk]),
            {"next": "overdue"},
            follow=True,
        )
        self.assertRedirects(second_return, reverse("loans:staff_overdue"))
        self.assertContains(second_return, "Este empréstimo já foi devolvido.")
        loan.refresh_from_db()
        self.assertEqual(loan.returned_at, earlier_date)
        self.assertEqual(self.single_book.available_copies, 1)

    def test_lista_de_atrasados_h10_ordena_do_maior_para_o_menor_e_exclui_em_dia(self):
        self._login_as(self.librarian)
        today = timezone.localdate()
        Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=today - timedelta(days=18),
            due_date=today - timedelta(days=4),
        )
        Loan.objects.create(
            book=self.single_book,
            reader=self.other_reader,
            loaned_at=today - timedelta(days=25),
            due_date=today - timedelta(days=11),
        )
        # Em dia e devolvido não devem aparecer
        Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=today,
            due_date=today + timedelta(days=14),
        )
        Loan.objects.create(
            book=self.book,
            reader=self.other_reader,
            loaned_at=today - timedelta(days=30),
            due_date=today - timedelta(days=16),
            returned_at=today - timedelta(days=2),
        )

        response = self.client.get(reverse("loans:staff_overdue"))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")
        self.assertIn("11 dias", html)
        self.assertIn("4 dias", html)
        self.assertLess(html.index("Carlos Leitor"), html.index("Ana Leitora"))
        self.assertNotIn("16 dias", html)

        # Lista geral também mostra contagens e devoluções recentes
        list_response = self.client.get(reverse("loans:staff_list"))
        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, "3 em aberto")
        self.assertContains(list_response, "2 em atraso")
        self.assertContains(list_response, "Devoluções recentes")

    def test_autorizacao_leitor_nao_acessa_nem_altera_emprestimos_e_devolucoes(self):
        self._login_as(self.reader)
        today = timezone.localdate()
        loan = Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=today,
            due_date=today + timedelta(days=14),
        )

        self.assertEqual(self.client.get(reverse("loans:staff_list")).status_code, 403)
        self.assertEqual(
            self.client.get(reverse("loans:staff_create")).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse("loans:staff_overdue")).status_code, 403
        )

        create_attempt = self.client.post(
            reverse("loans:staff_create"),
            {"book": self.single_book.pk, "reader": self.reader.pk},
        )
        self.assertEqual(create_attempt.status_code, 403)
        self.assertEqual(Loan.objects.count(), 1)

        return_attempt = self.client.post(reverse("loans:staff_return", args=[loan.pk]))
        self.assertEqual(return_attempt.status_code, 403)
        loan.refresh_from_db()
        self.assertIsNone(loan.returned_at)

        home_response = self.client.get(reverse("home"))
        self.assertNotContains(home_response, reverse("loans:staff_create"))

    def test_usuario_anonimo_e_redirecionado_sem_alterar_banco(self):
        today = timezone.localdate()
        loan = Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=today,
            due_date=today + timedelta(days=14),
        )
        login_url = reverse("accounts:login")

        for url in [
            reverse("loans:staff_list"),
            reverse("loans:staff_create"),
            reverse("loans:staff_overdue"),
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertTrue(response["Location"].startswith(login_url))

        create_response = self.client.post(
            reverse("loans:staff_create"),
            {"book": self.single_book.pk, "reader": self.reader.pk},
        )
        self.assertEqual(create_response.status_code, 302)
        self.assertEqual(Loan.objects.count(), 1)

        return_response = self.client.post(
            reverse("loans:staff_return", args=[loan.pk])
        )
        self.assertEqual(return_response.status_code, 302)
        loan.refresh_from_db()
        self.assertIsNone(loan.returned_at)

    def test_csrf_e_exigido_em_emprestimo_e_devolucao(self):
        csrf_client = Client(enforce_csrf_checks=True)
        self.assertTrue(
            csrf_client.login(email=self.librarian.email, password=self.password)
        )
        today = timezone.localdate()
        loan = Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=today,
            due_date=today + timedelta(days=14),
        )

        create_response = csrf_client.post(
            reverse("loans:staff_create"),
            {"book": self.single_book.pk, "reader": self.reader.pk},
        )
        self.assertEqual(create_response.status_code, 403)
        self.assertEqual(Loan.objects.count(), 1)

        return_response = csrf_client.post(
            reverse("loans:staff_return", args=[loan.pk])
        )
        self.assertEqual(return_response.status_code, 403)
        loan.refresh_from_db()
        self.assertIsNone(loan.returned_at)
