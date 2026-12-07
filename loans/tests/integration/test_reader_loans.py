from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.http import Http404
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from catalog.models import Book
from loans.models import Loan
from loans.services import renewals


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class ReaderLoanCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.reader = User.objects.create_user("leitor@example.com", "Senha!8790")
        cls.other = User.objects.create_user("outro@example.com", "Senha!8790")
        cls.librarian = User.objects.create_user(
            "biblio@example.com", "Senha!8790", role=User.Role.LIBRARIAN
        )
        cls.book = Book.objects.create(
            title="Minha leitura", author="Autora de teste", total_copies=10
        )
        cls.other_book = Book.objects.create(
            title="Leitura de outra pessoa", author="Outro autor", total_copies=10
        )

    def setUp(self):
        self.today = timezone.localdate()
        self.list_url = reverse("loans:my_loans")

    def make_loan(self, **changes):
        values = {
            "book": self.book,
            "reader": self.reader,
            "borrowed_on": self.today - timedelta(days=5),
            "due_date": self.today + timedelta(days=9),
        }
        return Loan.objects.create(**(values | changes))

    def snapshot(self):
        return list(Loan.objects.order_by("pk").values())


class MyLoanListTests(ReaderLoanCase):
    def test_anonymous_reader_is_redirected_without_changing_loans(self):
        self.make_loan()
        before = self.snapshot()
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("accounts:login")))
        self.assertEqual(self.snapshot(), before)

    def test_list_shows_only_own_loans_and_dates(self):
        own = self.make_loan()
        self.make_loan(reader=self.other, book=self.other_book)
        self.client.force_login(self.reader)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.book.title)
        self.assertContains(response, own.due_date.strftime("%d/%m/%Y"))
        self.assertNotContains(response, self.other_book.title)
        self.assertNotContains(response, self.other.email)
        self.assertEqual(list(response.context["loans"]), [own])

    def test_query_parameter_cannot_select_another_reader(self):
        own = self.make_loan()
        self.make_loan(reader=self.other, book=self.other_book)
        self.client.force_login(self.reader)
        before = self.snapshot()
        response = self.client.get(self.list_url, {"reader": self.other.pk})
        self.assertEqual(list(response.context["loans"]), [own])
        self.assertNotContains(response, self.other_book.title)
        self.assertEqual(self.snapshot(), before)

    def test_empty_list_is_explained(self):
        self.client.force_login(self.reader)
        self.assertContains(
            self.client.get(self.list_url), "Você ainda não tem empréstimos."
        )

    def test_only_open_overdue_loans_are_highlighted(self):
        self.make_loan(due_date=self.today - timedelta(days=1))
        self.make_loan(due_date=self.today)
        self.make_loan(due_date=self.today - timedelta(days=2), returned_on=self.today)
        self.client.force_login(self.reader)
        response = self.client.get(self.list_url)
        self.assertContains(response, 'class="loan-card overdue"', count=1)
        self.assertContains(response, "Em atraso", count=1)
        self.assertContains(response, "Devolvido em")

    def test_librarian_cannot_enter_reader_area_or_change_loans(self):
        self.make_loan()
        before = self.snapshot()
        self.client.force_login(self.librarian)
        self.assertEqual(self.client.get(self.list_url).status_code, 403)
        self.assertEqual(self.snapshot(), before)

    def test_inactive_account_cannot_enter_reader_area(self):
        self.make_loan()
        self.reader.is_active = False
        self.reader.save(update_fields=["is_active"])
        self.client.force_login(self.reader)
        before = self.snapshot()
        self.assertEqual(self.client.get(self.list_url).status_code, 302)
        self.assertEqual(self.snapshot(), before)


class RenewalFlowTests(ReaderLoanCase):
    def setUp(self):
        super().setUp()
        self.loan = self.make_loan()
        self.url = reverse("loans:renew", args=[self.loan.pk])
        self.client.force_login(self.reader)

    def test_renewal_adds_seven_days_to_existing_deadline(self):
        original_due = self.loan.due_date
        borrowed_on = self.loan.borrowed_on
        other = self.make_loan(reader=self.other, book=self.other_book)
        other_before = Loan.objects.values().get(pk=other.pk)
        response = self.client.post(self.url, follow=True)
        self.assertContains(response, "Empréstimo renovado.")
        self.loan.refresh_from_db()
        self.assertEqual(self.loan.due_date, original_due + timedelta(days=7))
        self.assertEqual(self.loan.borrowed_on, borrowed_on)
        self.assertTrue(self.loan.renewed)
        self.assertEqual(Loan.objects.values().get(pk=other.pk), other_before)
        self.assertContains(response, self.loan.due_date.strftime("%d/%m/%Y"))

    def test_loan_due_today_can_be_renewed(self):
        self.loan.due_date = self.today
        self.loan.save(update_fields=["due_date"])
        self.assertRedirects(self.client.post(self.url), self.list_url)
        self.loan.refresh_from_db()
        self.assertEqual(self.loan.due_date, self.today + timedelta(days=7))

    def test_second_post_does_not_add_another_seven_days(self):
        self.client.post(self.url)
        before = self.snapshot()
        response = self.client.post(self.url, follow=True)
        self.assertContains(response, "Este empréstimo já foi renovado uma vez.")
        self.assertEqual(self.snapshot(), before)

    def test_overdue_renewed_and_returned_loans_are_refused_without_mutation(self):
        cases = [
            ({"due_date": self.today - timedelta(days=1)}, "em atraso"),
            ({"renewed": True}, "já foi renovado"),
            ({"returned_on": self.today}, "já foi devolvido"),
        ]
        for changes, message in cases:
            with self.subTest(changes=changes):
                loan = self.make_loan(**changes)
                before = self.snapshot()
                response = self.client.post(
                    reverse("loans:renew", args=[loan.pk]), follow=True
                )
                self.assertContains(response, message)
                self.assertEqual(self.snapshot(), before)

    def test_get_cannot_renew_or_mutate_the_loan(self):
        before = self.snapshot()
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(self.snapshot(), before)

    def test_another_readers_loan_is_hidden_and_unchanged(self):
        other = self.make_loan(reader=self.other, book=self.other_book)
        before = self.snapshot()
        response = self.client.post(reverse("loans:renew", args=[other.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertNotContains(response, self.other_book.title, status_code=404)
        self.assertEqual(self.snapshot(), before)

    def test_nonexistent_loan_returns_404_without_writing(self):
        before = self.snapshot()
        response = self.client.post(reverse("loans:renew", args=[2147483647]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.snapshot(), before)

    def test_librarian_cannot_renew_reader_loan(self):
        self.client.force_login(self.librarian)
        before = self.snapshot()
        self.assertEqual(self.client.post(self.url).status_code, 403)
        self.assertEqual(self.snapshot(), before)

    def test_anonymous_post_is_redirected_without_writing(self):
        self.client.logout()
        before = self.snapshot()
        self.assertEqual(self.client.post(self.url).status_code, 302)
        self.assertEqual(self.snapshot(), before)

    def test_inactive_account_cannot_renew(self):
        self.reader.is_active = False
        self.reader.save(update_fields=["is_active"])
        before = self.snapshot()
        self.assertEqual(self.client.post(self.url).status_code, 302)
        self.assertEqual(self.snapshot(), before)

    def test_post_without_csrf_is_rejected_without_writing(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.reader)
        before = self.snapshot()
        self.assertEqual(client.post(self.url).status_code, 403)
        self.assertEqual(self.snapshot(), before)

    def test_post_with_valid_csrf_renews(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.reader)
        client.get(self.list_url)
        response = client.post(
            self.url, {"csrfmiddlewaretoken": client.cookies["csrftoken"].value}
        )
        self.assertRedirects(response, self.list_url)
        self.loan.refresh_from_db()
        self.assertTrue(self.loan.renewed)

    def test_service_also_rejects_wrong_owner_without_mutating(self):
        before = self.snapshot()
        with self.assertRaises(Http404):
            renewals.renew_loan(loan_id=self.loan.pk, reader=self.other)
        self.assertEqual(self.snapshot(), before)

    def test_service_also_rejects_inactive_or_non_reader(self):
        self.reader.is_active = False
        before = self.snapshot()
        for actor in (AnonymousUser(), self.librarian, self.reader):
            with self.subTest(actor=str(actor)):
                with self.assertRaises(PermissionDenied):
                    renewals.renew_loan(loan_id=self.loan.pk, reader=actor)
                self.assertEqual(self.snapshot(), before)

    def test_concurrent_renewal_or_return_is_not_overwritten(self):
        original_get = renewals.get_object_or_404
        original_due = self.loan.due_date
        for changes in (
            {"renewed": True, "due_date": original_due + timedelta(days=7)},
            {"returned_on": self.today},
        ):
            with self.subTest(changes=changes):
                Loan.objects.filter(pk=self.loan.pk).update(
                    renewed=False, returned_on=None, due_date=original_due
                )

                def change_after_read(*args, **kwargs):
                    stale = original_get(*args, **kwargs)
                    Loan.objects.filter(pk=stale.pk).update(**changes)
                    return stale

                with patch(
                    "loans.services.renewals.get_object_or_404",
                    side_effect=change_after_read,
                ):
                    response = self.client.post(self.url, follow=True)
                self.assertContains(response, "Este empréstimo foi alterado.")
                self.loan.refresh_from_db()
                self.assertEqual(
                    self.loan.due_date, changes.get("due_date", original_due)
                )
                self.assertEqual(self.loan.renewed, changes.get("renewed", False))
                self.assertEqual(self.loan.returned_on, changes.get("returned_on"))


class SharedModelIntegrityTests(ReaderLoanCase):
    def test_database_rejects_zero_or_negative_book_quantity(self):
        before = Book.objects.count()
        for quantity in (0, -1):
            with self.subTest(quantity=quantity):
                with self.assertRaises(IntegrityError), transaction.atomic():
                    Book.objects.create(
                        title="Inválido", author="Autor", total_copies=quantity
                    )
                self.assertEqual(Book.objects.count(), before)

    def test_database_rejects_deadline_before_borrowing(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make_loan(due_date=self.today - timedelta(days=6))
        self.assertEqual(Loan.objects.count(), 0)

    def test_database_rejects_return_before_borrowing(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make_loan(returned_on=self.today - timedelta(days=6))
        self.assertEqual(Loan.objects.count(), 0)

    def test_book_and_reader_with_history_are_protected_from_deletion(self):
        self.make_loan()
        before = self.snapshot()
        for instance in (self.book, self.reader):
            with self.subTest(instance=str(instance)):
                with self.assertRaises(ProtectedError):
                    instance.delete()
                self.assertEqual(self.snapshot(), before)
