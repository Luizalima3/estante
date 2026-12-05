from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView

from .forms import SignupForm
from .models import User


class SignupView(CreateView):
    form_class = SignupForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("accounts:login")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        try:
            with transaction.atomic():
                self.object = form.save()
        except IntegrityError:
            exists = User.objects.filter(
                email__iexact=form.cleaned_data["email"]
            ).exists()
            if not exists:
                raise
            form.add_error("email", "Já existe uma conta com esse e-mail.")
            return self.form_invalid(form)
        messages.success(self.request, "Conta criada. Entre com seu e-mail e senha.")
        return redirect(self.success_url)
