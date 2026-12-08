from django.urls import include, path
from django.views.generic import TemplateView

from loans.views import reader

urlpatterns = [
    path("meus-emprestimos/", reader.my_loans, name="my_loans_legacy"),
    path("meus-emprestimos/<int:pk>/renovar/", reader.renew, name="renew_legacy"),
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("contas/", include("accounts.urls")),
    path("livros/", include("catalog.urls")),
    path("emprestimos/", include("loans.urls")),
]
