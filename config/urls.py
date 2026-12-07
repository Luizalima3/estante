from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("contas/", include("accounts.urls")),
    path("meus-emprestimos/", include("loans.urls")),
]
