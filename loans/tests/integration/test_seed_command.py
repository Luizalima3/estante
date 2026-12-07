from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from accounts.models import User
from catalog.models import Book
from loans.management.commands.seed_estante import DEMO_PASSWORD
from loans.models import Loan
from loans.services.lending import (
    LoanRuleError,
    create_loan,
    list_overdue_loans,
)


class SeedEstanteCommandTests(TestCase):
    def test_seed_cria_contas_livros_e_cenarios_das_tres_recusas_de_forma_idempotente(
        self,
    ):
        out1 = StringIO()
        call_command("seed_estante", stdout=out1)
        self.assertIn("6 usuários", out1.getvalue())
        self.assertIn("7 livros", out1.getvalue())
        self.assertIn("8 empréstimos", out1.getvalue())

        # Segunda execução não duplica nada
        out2 = StringIO()
        call_command("seed_estante", stdout=out2)
        self.assertIn("0 usuários", out2.getvalue())
        self.assertIn("0 livros", out2.getvalue())
        self.assertIn("0 empréstimos", out2.getvalue())

        self.assertEqual(User.objects.count(), 6)
        self.assertEqual(Book.objects.count(), 7)
        self.assertEqual(Loan.objects.count(), 8)

        # Contas por papel autenticam com a senha documentada
        librarian = User.objects.get(email="bibliotecario@estante.local")
        ana = User.objects.get(email="ana@estante.local")
        bruno = User.objects.get(email="bruno@estante.local")
        carla = User.objects.get(email="carla@estante.local")
        elena = User.objects.get(email="elena@estante.local")

        self.assertEqual(librarian.role, User.Role.LIBRARIAN)
        self.assertTrue(librarian.check_password(DEMO_PASSWORD))
        self.assertTrue(ana.check_password(DEMO_PASSWORD))

        # Cenário H5: Ana tem um empréstimo já renovado e um ainda não renovado
        self.assertTrue(
            Loan.objects.filter(
                reader=ana, renewed=True, returned_at__isnull=True
            ).exists()
        )
        self.assertTrue(
            Loan.objects.filter(
                reader=ana, renewed=False, returned_at__isnull=True
            ).exists()
        )

        # Cenário recusa H7: Vidas Secas sem exemplar disponível
        vidas_secas = Book.objects.get(title="Vidas Secas")
        self.assertEqual(vidas_secas.available_copies, 0)
        with self.assertRaises(LoanRuleError):
            create_loan(book=vidas_secas, reader=elena)

        # Cenário recusa H8: Carla (3 em aberto) e Bruno (atrasado)
        auto = Book.objects.get(title="O Auto da Compadecida")
        with self.assertRaisesRegex(LoanRuleError, "3 empréstimos em aberto"):
            create_loan(book=auto, reader=carla)
        with self.assertRaisesRegex(LoanRuleError, "atraso"):
            create_loan(book=auto, reader=bruno)

        # Cenário H10: atrasados ordenados (Diego 12d antes de Bruno 5d)
        overdue = list_overdue_loans()
        self.assertEqual(len(overdue), 2)
        self.assertGreater(overdue[0].overdue_days, overdue[1].overdue_days)
        self.assertEqual(overdue[0].reader.email, "diego@estante.local")
        self.assertEqual(overdue[1].reader.email, "bruno@estante.local")
