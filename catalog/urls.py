from django.urls import path

from catalog import views

app_name = "catalog"

urlpatterns = [
    path("", views.book_search, name="book_search"),
    path("novo/", views.book_create, name="book_create"),
    path("<int:pk>/editar/", views.book_edit, name="book_edit"),
]
