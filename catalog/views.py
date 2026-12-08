from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from catalog.models import Book

BOOKS_PER_PAGE = 20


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
