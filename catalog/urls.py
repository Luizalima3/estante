from django.urls import path

from catalog import views

app_name = "catalog"

urlpatterns = [
    path("", views.book_search, name="book_search"),
]
