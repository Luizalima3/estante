from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import EmailAuthenticationForm
from .views import SignupView

app_name = "accounts"

urlpatterns = [
    path("cadastro/", SignupView.as_view(), name="signup"),
    path(
        "entrar/",
        LoginView.as_view(
            template_name="accounts/login.html",
            authentication_form=EmailAuthenticationForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("sair/", LogoutView.as_view(), name="logout"),
]
