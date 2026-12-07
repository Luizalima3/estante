from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import SimpleTestCase

from accounts.models import User
from catalog.models import Book
from loans.models import Loan, default_due_date
from loans.services.renewals import renew_loan


class LoanRuleTests(SimpleTestCase):
    today = date(2026, 12, 7)

    def make_loan(self, **changes):
        values = {
            "loaned_at": self.today - timedelta(days=5),
            "due_date": self.today + timedelta(days=9),
        }
        return Loan(**(values | changes))

    def test_default_due_date_is_fourteen_days_after_local_today(self):
        with patch("loans.models.timezone.localdate", return_value=self.today):
            self.assertEqual(default_due_date(), self.today + timedelta(days=14))
            self.assertEqual(Loan().due_date, self.today + timedelta(days=14))

    def test_open_loan_with_future_deadline_can_be_renewed(self):
        loan = self.make_loan()
        self.assertEqual(loan.renewal_block_reason(today=self.today), "")
        with patch("loans.models.timezone.localdate", return_value=self.today):
            self.assertTrue(loan.can_renew)
            self.assertFalse(loan.is_overdue())

    def test_due_today_is_not_overdue_and_can_be_renewed(self):
        loan = self.make_loan(due_date=self.today)
        with patch("loans.models.timezone.localdate", return_value=self.today):
            self.assertFalse(loan.is_overdue())
            self.assertTrue(loan.can_renew)

    def test_open_loan_due_yesterday_is_overdue_and_cannot_be_renewed(self):
        loan = self.make_loan(due_date=self.today - timedelta(days=1))
        with patch("loans.models.timezone.localdate", return_value=self.today):
            self.assertTrue(loan.is_overdue())
            self.assertFalse(loan.can_renew)
        self.assertEqual(
            loan.renewal_block_reason(today=self.today),
            "Empréstimos em atraso não podem ser renovados.",
        )

    def test_already_renewed_loan_is_rejected(self):
        loan = self.make_loan(renewed=True)
        self.assertEqual(
            loan.renewal_block_reason(today=self.today),
            "Este empréstimo já foi renovado uma vez.",
        )

    def test_returned_loan_is_not_overdue_and_cannot_be_renewed(self):
        loan = self.make_loan(
            due_date=self.today - timedelta(days=1), returned_at=self.today
        )
        with patch("loans.models.timezone.localdate", return_value=self.today):
            self.assertFalse(loan.is_overdue())
            self.assertFalse(loan.can_renew)
        self.assertEqual(
            loan.renewal_block_reason(today=self.today),
            "Este empréstimo já foi devolvido.",
        )

    def test_loan_string_identifies_book_and_reader(self):
        loan = self.make_loan(
            book=Book(title="Livro de teste", author="Autor"),
            reader=User(email="leitor@example.com", name="Leitor"),
        )
        self.assertEqual(str(loan), "Livro de teste -> Leitor")


class RenewalAuthorizationTests(SimpleTestCase):
    def test_service_rejects_unauthorized_actor_before_accessing_database(self):
        actors = [
            AnonymousUser(),
            User(email="inativo@example.com", is_active=False),
            User(email="biblio@example.com", role=User.Role.LIBRARIAN),
        ]
        for actor in actors:
            with self.subTest(actor=str(actor)):
                with self.assertRaises(PermissionDenied):
                    renew_loan(loan_id=1, reader=actor)


class BookRuleTests(SimpleTestCase):
    def test_book_requires_at_least_one_copy(self):
        for quantity in (0, -1):
            with self.subTest(quantity=quantity):
                book = Book(title="Livro", author="Autor", total_copies=quantity)
                with self.assertRaises(ValidationError):
                    book.clean_fields()

    def test_book_has_one_copy_by_default_and_displays_its_title(self):
        book = Book(title="Livro", author="Autor")
        book.clean_fields()
        self.assertEqual(book.total_copies, 1)
        self.assertEqual(str(book), "Livro — Autor")
