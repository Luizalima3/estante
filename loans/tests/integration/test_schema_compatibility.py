from datetime import timedelta
from importlib import import_module

from django.db import connection
from django.test import TransactionTestCase, override_settings
from django.utils import timezone

from accounts.models import User
from catalog.models import Book
from loans.models import Loan


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class LegacySchemaTests(TransactionTestCase):
    def setUp(self):
        reader = User.objects.create_user("legacy@example.com", "Senha!1234")
        book = Book.objects.create(title="Histórico", author="Autor")
        self.loan = Loan.objects.create(
            book=book,
            reader=reader,
            loaned_at=timezone.localdate() - timedelta(days=2),
            due_date=timezone.localdate() + timedelta(days=12),
        )
        self.before = Loan.objects.values().get(pk=self.loan.pk)

    def adopt(self):
        migration = import_module("loans.migrations.0002_legacy_reader_columns")
        with connection.schema_editor() as editor:
            migration.adopt_legacy_columns(None, editor)

    def test_canonical_schema_is_unchanged(self):
        self.adopt()
        self.assertEqual(Loan.objects.values().get(pk=self.loan.pk), self.before)

    def test_legacy_columns_are_converted_without_losing_history(self):
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    'ALTER TABLE "loans_loan" RENAME COLUMN '
                    '"loaned_at" TO "borrowed_on"'
                )
                cursor.execute(
                    'ALTER TABLE "loans_loan" RENAME COLUMN '
                    '"returned_at" TO "returned_on"'
                )
            self.adopt()
            self.assertEqual(Loan.objects.values().get(pk=self.loan.pk), self.before)
        finally:
            self.adopt()
