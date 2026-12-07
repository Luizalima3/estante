from datetime import date, timedelta

from django.test import TestCase

from accounts.models import User
from catalog.models import Book
from loans.models import Loan
from loans.services.lending import (
    LoanRuleError,
    create_loan,
    get_reader_status,
    list_overdue_loans,
    return_loan,
)


class LendingServiceUnitTests(TestCase):
    def setUp(self):
        self.today = date(2026, 12, 7)
        self.reader = User.objects.create_user(
            email="ana@example.com",
            password="SenhaForte123!",
            name="Ana Leitora",
            role=User.Role.READER,
        )
        self.other_reader = User.objects.create_user(
            email="bruno@example.com",
            password="SenhaForte123!",
            name="Bruno Leitor",
            role=User.Role.READER,
        )
        self.librarian = User.objects.create_user(
            email="bib@example.com",
            password="SenhaForte123!",
            name="Bia Bibliotecária",
            role=User.Role.LIBRARIAN,
        )
        self.book = Book.objects.create(
            title="Dom Casmurro",
            author="Machado de Assis",
            total_copies=2,
        )

    def test_emprestimo_permitido_vence_em_14_dias_e_reduz_disponibilidade(self):
        loan = create_loan(book=self.book, reader=self.reader, loan_date=self.today)

        self.assertEqual(loan.loaned_at, self.today)
        self.assertEqual(loan.due_date, self.today + timedelta(days=14))
        self.assertIsNone(loan.returned_at)
        self.assertFalse(loan.renewed)
        self.assertEqual(str(loan), "Dom Casmurro -> Ana Leitora")
        self.assertEqual(self.book.available_copies, 1)
        self.assertFalse(loan.is_overdue(reference_date=self.today))
        self.assertEqual(loan.days_overdue(reference_date=self.today), 0)

    def test_recusa_emprestimo_sem_exemplar_disponivel(self):
        single_book = Book.objects.create(
            title="Vidas Secas",
            author="Graciliano Ramos",
            total_copies=1,
        )
        create_loan(book=single_book, reader=self.other_reader, loan_date=self.today)

        with self.assertRaisesRegex(LoanRuleError, "exemplares disponíveis"):
            create_loan(book=single_book, reader=self.reader, loan_date=self.today)

        self.assertEqual(Loan.objects.filter(book=single_book).count(), 1)

    def test_recusa_emprestimo_para_leitor_com_tres_livros_em_aberto(self):
        books = [
            Book.objects.create(title=f"Livro {i}", author="Autor", total_copies=2)
            for i in range(4)
        ]
        for book in books[:3]:
            create_loan(book=book, reader=self.reader, loan_date=self.today)

        status = get_reader_status(self.reader, reference_date=self.today)
        self.assertEqual(status["open_count"], 3)
        self.assertTrue(status["reached_limit"])
        self.assertFalse(status["can_borrow"])

        with self.assertRaisesRegex(LoanRuleError, "3 empréstimos em aberto"):
            create_loan(book=books[3], reader=self.reader, loan_date=self.today)

        self.assertEqual(Loan.objects.filter(reader=self.reader).count(), 3)

    def test_recusa_emprestimo_para_leitor_com_atraso(self):
        Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=self.today - timedelta(days=20),
            due_date=self.today - timedelta(days=6),
        )
        other_book = Book.objects.create(
            title="Capitães da Areia",
            author="Jorge Amado",
            total_copies=2,
        )

        status = get_reader_status(self.reader, reference_date=self.today)
        self.assertTrue(status["has_overdue"])
        self.assertFalse(status["can_borrow"])

        with self.assertRaisesRegex(LoanRuleError, "empréstimo em atraso"):
            create_loan(book=other_book, reader=self.reader, loan_date=self.today)

        self.assertEqual(Loan.objects.filter(reader=self.reader).count(), 1)

    def test_recusa_emprestimo_para_bibliotecario_ou_leitor_inativo(self):
        with self.assertRaisesRegex(LoanRuleError, "leitores ativos"):
            create_loan(book=self.book, reader=self.librarian, loan_date=self.today)

        self.reader.is_active = False
        self.reader.save(update_fields=["is_active"])
        with self.assertRaisesRegex(LoanRuleError, "leitores ativos"):
            create_loan(book=self.book, reader=self.reader, loan_date=self.today)

        self.assertEqual(Loan.objects.count(), 0)

    def test_devolucao_aumenta_disponibilidade_e_rejeita_segunda_devolucao(self):
        loan = create_loan(book=self.book, reader=self.reader, loan_date=self.today)
        self.assertEqual(self.book.available_copies, 1)

        returned = return_loan(loan=loan, return_date=self.today + timedelta(days=3))
        self.assertEqual(returned.returned_at, self.today + timedelta(days=3))
        self.assertTrue(returned.is_returned)
        self.assertFalse(
            returned.is_overdue(reference_date=self.today + timedelta(days=30))
        )
        self.assertEqual(self.book.available_copies, 2)

        with self.assertRaisesRegex(LoanRuleError, "já foi devolvido"):
            return_loan(loan=returned, return_date=self.today + timedelta(days=5))

        returned.refresh_from_db()
        self.assertEqual(returned.returned_at, self.today + timedelta(days=3))
        self.assertEqual(self.book.available_copies, 2)

    def test_lista_de_atrasados_exclui_devolvidos_e_em_dia_e_ordena_por_maior_atraso(
        self,
    ):
        loan_2_days = Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=self.today - timedelta(days=16),
            due_date=self.today - timedelta(days=2),
        )
        loan_10_days = Loan.objects.create(
            book=self.book,
            reader=self.other_reader,
            loaned_at=self.today - timedelta(days=24),
            due_date=self.today - timedelta(days=10),
        )
        # Vencendo hoje (não atrasado ainda)
        Loan.objects.create(
            book=self.book,
            reader=self.reader,
            loaned_at=self.today - timedelta(days=14),
            due_date=self.today,
        )
        # Devolvido (mesmo com due_date no passado, não aparece)
        Loan.objects.create(
            book=self.book,
            reader=self.other_reader,
            loaned_at=self.today - timedelta(days=30),
            due_date=self.today - timedelta(days=16),
            returned_at=self.today - timedelta(days=1),
        )

        overdue = list_overdue_loans(reference_date=self.today)

        self.assertEqual(
            [loan.pk for loan in overdue], [loan_10_days.pk, loan_2_days.pk]
        )
        self.assertEqual([loan.overdue_days for loan in overdue], [10, 2])
