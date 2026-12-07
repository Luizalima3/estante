from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from catalog.models import Book
from loans.models import Loan
from loans.services.renewals import renew_loan


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class CrossRoleWorkflowTests(TestCase):
    def setUp(self):
        self.reader = User.objects.create_user(
            "fluxo@example.com", "Senha!1234", name="Leitor do fluxo"
        )
        self.librarian = User.objects.create_user(
            "fluxobib@example.com", "Senha!1234", role=User.Role.LIBRARIAN
        )
        self.book = Book.objects.create(title="Fluxo completo", author="Autor")

    def create_through_staff_screen(self):
        self.client.force_login(self.librarian)
        response = self.client.post(
            reverse("loans:staff_create"),
            {"book": self.book.pk, "reader": self.reader.pk},
        )
        self.assertRedirects(response, reverse("loans:staff_list"))
        return Loan.objects.get(book=self.book, reader=self.reader)

    def test_lending_renewal_return_and_final_refusal_share_the_same_record(self):
        loan = self.create_through_staff_screen()
        self.assertEqual(self.book.available_copies, 0)
        original_due = loan.due_date
        self.client.force_login(self.reader)
        self.assertContains(self.client.get(reverse("loans:my_loans")), self.book.title)
        response = self.client.post(reverse("loans:renew", args=[loan.pk]))
        self.assertRedirects(response, reverse("loans:my_loans"))
        loan.refresh_from_db()
        self.assertEqual(loan.due_date, original_due + timedelta(days=7))
        self.assertEqual(self.book.available_copies, 0)
        self.client.force_login(self.librarian)
        response = self.client.post(reverse("loans:staff_return", args=[loan.pk]))
        self.assertRedirects(response, reverse("loans:staff_list"))
        self.assertEqual(self.book.available_copies, 1)
        self.client.force_login(self.reader)
        before = Loan.objects.values().get(pk=loan.pk)
        response = self.client.post(reverse("loans:renew", args=[loan.pk]), follow=True)
        self.assertContains(response, "já foi devolvido")
        self.assertEqual(Loan.objects.values().get(pk=loan.pk), before)

    def test_existing_reader_urls_remain_available(self):
        loan = self.create_through_staff_screen()
        self.client.force_login(self.reader)
        self.assertContains(self.client.get("/meus-emprestimos/"), self.book.title)
        response = self.client.post(f"/meus-emprestimos/{loan.pk}/renovar/")
        self.assertRedirects(response, reverse("loans:my_loans"))
        loan.refresh_from_db()
        self.assertTrue(loan.renewed)

    def test_reloading_seed_after_renewal_does_not_duplicate_or_reset_history(self):
        call_command("seed_estante", stdout=StringIO())
        reader = User.objects.get(email="ana@estante.local")
        loan = Loan.objects.get(reader=reader, book__title="Dom Casmurro")
        renew_loan(loan_id=loan.pk, reader=reader)
        before = list(Loan.objects.order_by("pk").values())
        call_command("seed_estante", stdout=StringIO())
        self.assertEqual(list(Loan.objects.order_by("pk").values()), before)
