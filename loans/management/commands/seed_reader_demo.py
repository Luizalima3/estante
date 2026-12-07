from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from catalog.models import Book
from loans.models import Loan

DEMO_PASSWORD = "EstanteDemo!2026"


class Command(BaseCommand):
    help = "Cria contas e empréstimos de demonstração para H4/H5."

    def demo_user(self, email, name, role):
        user, created = User.objects.get_or_create(
            email=email, defaults={"name": name, "role": role}
        )
        if user.role != role:
            raise CommandError(
                f"A conta {email} já existe com outro papel; nenhum dado foi alterado."
            )
        if created:
            user.set_password(DEMO_PASSWORD)
            user.save(update_fields=["password"])
        return user

    @transaction.atomic
    def handle(self, *args, **options):
        reader = self.demo_user(
            "leitor@estante.test", "Leitor de demonstração", User.Role.READER
        )
        other = self.demo_user(
            "outroleitor@estante.test", "Outro leitor", User.Role.READER
        )
        self.demo_user(
            "bibliotecario@estante.test",
            "Bibliotecário de demonstração",
            User.Role.LIBRARIAN,
        )
        today = timezone.localdate()
        scenarios = [
            ("Prazo aberto", reader, -2, 12, None, False),
            ("Em atraso", reader, -20, -6, None, False),
            ("Já renovado", reader, -15, 6, None, True),
            ("Já devolvido", reader, -16, -2, -3, False),
            ("Livro do outro leitor", other, -1, 13, None, False),
        ]
        for title, owner, borrowed, due, returned, renewed in scenarios:
            book, _ = Book.objects.get_or_create(
                title=f"Demonstração: {title}", author="Estante (demonstração)"
            )
            Loan.objects.get_or_create(
                reader=owner,
                book=book,
                defaults={
                    "borrowed_on": today + timedelta(days=borrowed),
                    "due_date": today + timedelta(days=due),
                    "returned_on": (
                        today + timedelta(days=returned)
                        if returned is not None
                        else None
                    ),
                    "renewed": renewed,
                },
            )
        self.stdout.write(self.style.SUCCESS("Dados de demonstração disponíveis."))
        self.stdout.write(
            "Contas: leitor@estante.test, outroleitor@estante.test e "
            "bibliotecario@estante.test"
        )
        self.stdout.write(f"Senha das contas novas: {DEMO_PASSWORD}")
        self.stdout.write("Contas e empréstimos existentes não foram redefinidos.")
