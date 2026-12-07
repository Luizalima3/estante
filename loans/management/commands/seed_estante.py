from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from catalog.models import Book
from loans.models import Loan

DEMO_PASSWORD = "Estante123!"

DEMO_USERS = [
    ("bibliotecario@estante.local", "Beatriz Bibliotecária", User.Role.LIBRARIAN),
    ("ana@estante.local", "Ana Leitora", User.Role.READER),
    ("bruno@estante.local", "Bruno Atrasado", User.Role.READER),
    ("carla@estante.local", "Carla Limite", User.Role.READER),
    ("diego@estante.local", "Diego Histórico", User.Role.READER),
    ("elena@estante.local", "Elena Disponível", User.Role.READER),
]

DEMO_BOOKS = [
    ("Dom Casmurro", "Machado de Assis", 3),
    ("Memórias Póstumas de Brás Cubas", "Machado de Assis", 2),
    ("Capitães da Areia", "Jorge Amado", 2),
    ("Vidas Secas", "Graciliano Ramos", 1),
    ("A Hora da Estrela", "Clarice Lispector", 2),
    ("Grande Sertão: Veredas", "João Guimarães Rosa", 2),
    ("O Auto da Compadecida", "Ariano Suassuna", 3),
]


class Command(BaseCommand):
    help = (
        "Carrega dados iniciais idempotentes com contas de demonstração e "
        "cenários prontos para demonstrar as três recusas (H5, H7 e H8)."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()

        users = {}
        created_users = 0
        for email, name, role in DEMO_USERS:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"name": name, "role": role, "is_active": True},
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save(update_fields=["password"])
                created_users += 1
            users[email] = user

        books = {}
        created_books = 0
        for title, author, total_copies in DEMO_BOOKS:
            book, created = Book.objects.get_or_create(
                title=title,
                author=author,
                defaults={"total_copies": total_copies},
            )
            if created:
                created_books += 1
            books[title] = book

        # Cenários cobrindo H4, H5 (permitido + já renovado + atrasado),
        # H7 (Vidas Secas e A Hora da Estrela sem exemplar disponível),
        # H8 (Bruno com atraso; Carla com 3 em aberto) e H10 (atrasos 12d > 5d).
        loan_specs = [
            # Ana: 1 em dia não renovado (H5 permitido) + 1 já renovado (recusa H5)
            {
                "book": books["Dom Casmurro"],
                "reader": users["ana@estante.local"],
                "loaned_at": today - timedelta(days=4),
                "due_date": today + timedelta(days=10),
                "returned_at": None,
                "renewed": False,
            },
            {
                "book": books["Capitães da Areia"],
                "reader": users["ana@estante.local"],
                "loaned_at": today - timedelta(days=10),
                "due_date": today + timedelta(days=11),
                "returned_at": None,
                "renewed": True,
            },
            # Bruno: 1 atrasado há 5 dias com o único exemplar de Vidas Secas
            # (recusa H5 por atraso, recusa H7 sem exemplar, recusa H8 por atraso, H10)
            {
                "book": books["Vidas Secas"],
                "reader": users["bruno@estante.local"],
                "loaned_at": today - timedelta(days=19),
                "due_date": today - timedelta(days=5),
                "returned_at": None,
                "renewed": False,
            },
            # Carla: 3 empréstimos em aberto em dia (recusa H8 por limite de 3 livros)
            {
                "book": books["A Hora da Estrela"],
                "reader": users["carla@estante.local"],
                "loaned_at": today - timedelta(days=2),
                "due_date": today + timedelta(days=12),
                "returned_at": None,
                "renewed": False,
            },
            {
                "book": books["Grande Sertão: Veredas"],
                "reader": users["carla@estante.local"],
                "loaned_at": today - timedelta(days=3),
                "due_date": today + timedelta(days=11),
                "returned_at": None,
                "renewed": False,
            },
            {
                "book": books["Memórias Póstumas de Brás Cubas"],
                "reader": users["carla@estante.local"],
                "loaned_at": today - timedelta(days=5),
                "due_date": today + timedelta(days=9),
                "returned_at": None,
                "renewed": False,
            },
            # Diego: 1 atrasado há 12 dias (ordenação H10: 12d antes de 5d)
            # + 1 já devolvido (histórico de devolução)
            {
                "book": books["A Hora da Estrela"],
                "reader": users["diego@estante.local"],
                "loaned_at": today - timedelta(days=26),
                "due_date": today - timedelta(days=12),
                "returned_at": None,
                "renewed": False,
            },
            {
                "book": books["O Auto da Compadecida"],
                "reader": users["diego@estante.local"],
                "loaned_at": today - timedelta(days=20),
                "due_date": today - timedelta(days=6),
                "returned_at": today - timedelta(days=8),
                "renewed": False,
            },
        ]

        created_loans = 0
        for spec in loan_specs:
            _, created = Loan.objects.get_or_create(
                book=spec["book"],
                reader=spec["reader"],
                returned_at__isnull=(spec["returned_at"] is None),
                renewed=spec["renewed"],
                defaults={
                    "loaned_at": spec["loaned_at"],
                    "due_date": spec["due_date"],
                    "returned_at": spec["returned_at"],
                },
            )
            if created:
                created_loans += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Dados iniciais prontos: {created_users} usuários, "
                f"{created_books} livros e {created_loans} empréstimos criados."
            )
        )
