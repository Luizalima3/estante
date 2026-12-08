from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import redirect, render

from accounts.models import User
from catalog.forms import BookForm
from catalog.models import Book

BOOKS_PER_PAGE = 20


def librarian_required(view):
    @login_required
    def wrapped(request, *args, **kwargs):
        if request.user.role != User.Role.LIBRARIAN:
            messages.error(request, "Apenas bibliotecários podem alterar o acervo.")
            return redirect("catalog:book_search")
        return view(request, *args, **kwargs)

    return wrapped


@login_required
def book_search(request):
    query = (request.GET.get("q") or "").strip()
    books = Book.objects.all()
    if query:
        books = books.filter(
            Q(title__icontains=query) | Q(author__icontains=query)
        ).order_by("title", "author", "id")

    paginator = Paginator(books, BOOKS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "catalog/book_list.html",
        {"query": query, "page_obj": page_obj},
    )


@librarian_required
def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save()
        messages.success(request, f"Livro cadastrado: {book.title}.")
        return redirect("catalog:book_search")
    return render(
        request,
        "catalog/book_form.html",
        {"form": form, "is_create": True},
    )


@librarian_required
def book_edit(request, pk):
    book = Book.objects.get(pk=pk)
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        book = form.save()
        messages.success(
            request,
            f"Livro atualizado: {book.title} "
            f"({book.available_copies} de {book.total_copies} disponíveis).",
        )
        return redirect("catalog:book_search")
    return render(
        request,
        "catalog/book_form.html",
        {"form": form, "book": book, "is_create": False},
    )
