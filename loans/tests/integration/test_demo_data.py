from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from catalog.models import Book
from loans.management.commands.seed_reader_demo import DEMO_PASSWORD
from loans.models import Loan
from loans.services.renewals import renew_loan


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class DemoDataTests(TestCase):
    def seed(self):
        output = StringIO()
        call_command("seed_reader_demo", stdout=output)
        return output.getvalue()

    def test_demo_creates_login_for_each_role_and_five_scenarios(self):
        output = self.seed()
        self.assertIn("Dados de demonstração disponíveis.", output)
        self.assertEqual(User.objects.count(), 3)
        self.assertEqual(Book.objects.count(), 5)
        self.assertEqual(Loan.objects.count(), 5)
        self.assertEqual(User.objects.filter(role=User.Role.READER).count(), 2)
        for user in User.objects.all():
            with self.subTest(email=user.email):
                self.assertTrue(user.check_password(DEMO_PASSWORD))
                self.assertFalse(user.is_staff)
                self.assertFalse(user.is_superuser)
                self.assertTrue(
                    self.client.login(email=user.email, password=DEMO_PASSWORD)
                )
                self.client.logout()

    def test_rerunning_seed_preserves_passwords_renewals_and_row_counts(self):
        self.seed()
        reader = User.objects.get(email="leitor@estante.test")
        reader.set_password("OutraSenha!7612")
        reader.save(update_fields=["password"])
        loan = Loan.objects.get(book__title="Demonstração: Prazo aberto")
        old_due = loan.due_date
        renew_loan(loan_id=loan.pk, reader=reader)
        before = list(Loan.objects.order_by("pk").values())
        self.seed()
        reader.refresh_from_db()
        loan.refresh_from_db()
        self.assertTrue(reader.check_password("OutraSenha!7612"))
        self.assertEqual(loan.due_date, old_due + timedelta(days=7))
        self.assertTrue(loan.renewed)
        self.assertEqual(list(Loan.objects.order_by("pk").values()), before)
        self.assertEqual(User.objects.count(), 3)
        self.assertEqual(Book.objects.count(), 5)

    def test_existing_role_conflict_rolls_back_new_rows(self):
        existing = User.objects.create_user(
            "outroleitor@estante.test", "Senha!1234", role=User.Role.LIBRARIAN
        )
        with self.assertRaisesMessage(CommandError, "já existe com outro papel"):
            self.seed()
        self.assertEqual(User.objects.count(), 1)
        existing.refresh_from_db()
        self.assertEqual(existing.role, User.Role.LIBRARIAN)
        self.assertTrue(existing.check_password("Senha!1234"))
        self.assertEqual(Book.objects.count(), 0)
        self.assertEqual(Loan.objects.count(), 0)

    def test_demo_supports_reader_list_success_and_refusal(self):
        self.seed()
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "leitor@estante.test", "password": DEMO_PASSWORD},
        )
        self.assertRedirects(response, reverse("home"))
        response = self.client.get(reverse("loans:my_loans"))
        self.assertEqual(len(response.context["loans"]), 4)
        self.assertNotContains(response, "Demonstração: Livro do outro leitor")
        loan = Loan.objects.get(book__title="Demonstração: Prazo aberto")
        url = reverse("loans:renew", args=[loan.pk])
        self.assertContains(self.client.post(url, follow=True), "Empréstimo renovado.")
        before = Loan.objects.values().get(pk=loan.pk)
        response = self.client.post(url, follow=True)
        self.assertContains(response, "já foi renovado uma vez")
        self.assertEqual(Loan.objects.values().get(pk=loan.pk), before)
