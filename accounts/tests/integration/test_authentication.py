from unittest.mock import patch

from django.contrib.auth import SESSION_KEY
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from accounts.forms import SignupForm
from accounts.models import User

PASSWORD = "Trilha-Leitura!9482"


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class SignupTests(TestCase):
    def setUp(self):
        self.url = reverse("accounts:signup")
        self.data = {
            "name": "José Júnior",
            "email": "leitor@example.com",
            "password1": PASSWORD,
            "password2": PASSWORD,
        }

    def test_signup_page_is_available(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Crie sua conta de leitor")

    def test_signup_creates_reader_with_hashed_password_then_allows_email_login(self):
        response = self.client.post(self.url, self.data)
        self.assertRedirects(response, reverse("accounts:login"))
        user = User.objects.get(email=self.data["email"])
        self.assertTrue(user.check_password(PASSWORD))
        self.assertNotEqual(user.password, PASSWORD)
        self.assertEqual(user.role, User.Role.READER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertNotContains(response, PASSWORD, status_code=302)
        response = self.client.post(
            reverse("accounts:login"),
            {"username": self.data["email"], "password": PASSWORD},
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(self.client.session[SESSION_KEY], str(user.pk))

    def test_forged_privilege_fields_do_not_promote_public_account(self):
        forged = {
            **self.data,
            "role": User.Role.LIBRARIAN,
            "is_staff": "true",
            "is_superuser": "true",
            "groups": "1",
        }
        self.client.post(self.url, forged)
        user = User.objects.get()
        self.assertEqual(user.role, User.Role.READER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.groups.exists())

    def test_duplicate_email_is_case_insensitive(self):
        User.objects.create_user("leitor@example.com", PASSWORD)
        response = self.client.post(
            self.url, {**self.data, "email": " LEITOR@EXAMPLE.COM "}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Já existe uma conta com esse e-mail.")
        self.assertEqual(User.objects.count(), 1)

    def test_invalid_signup_data_is_rejected_without_creating_account(self):
        cases = [
            {"email": "invalido"},
            {"name": ""},
            {"password2": "Outra-Senha!987"},
            {"password1": "123", "password2": "123"},
        ]
        for change in cases:
            with self.subTest(change=change):
                response = self.client.post(self.url, {**self.data, **change})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].errors)
                self.assertEqual(User.objects.count(), 0)

    def test_authenticated_user_cannot_create_another_account(self):
        user = User.objects.create_user("existente@example.com", PASSWORD)
        self.client.force_login(user)
        for method in ("get", "post"):
            with self.subTest(method=method):
                data = self.data if method == "post" else {}
                response = getattr(self.client, method)(self.url, data)
                self.assertRedirects(response, reverse("home"))
                self.assertEqual(User.objects.count(), 1)

    def test_database_blocks_duplicate_even_when_save_is_bypassed(self):
        User.objects.create_user("leitor@example.com", PASSWORD)
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.bulk_create([User(email="LEITOR@example.com", name="Outro")])
        self.assertEqual(User.objects.count(), 1)

    def test_direct_save_also_normalizes_email(self):
        user = User(name="Leitor", email=" LEITOR@EXAMPLE.COM ")
        user.set_password(PASSWORD)
        user.save()
        user.refresh_from_db()
        self.assertEqual(user.email, "leitor@example.com")

    def test_concurrent_duplicate_returns_form_error(self):
        original = SignupForm._post_clean

        def create_competing_account_after_validation(form):
            original(form)
            User.objects.create_user(
                form.cleaned_data["email"], PASSWORD, name="Conta concorrente"
            )

        with patch.object(
            SignupForm, "_post_clean", create_competing_account_after_validation
        ):
            response = self.client.post(self.url, self.data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Já existe uma conta com esse e-mail.")
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.get().name, "Conta concorrente")

    def test_unrelated_database_error_is_not_reported_as_duplicate_email(self):
        with patch.object(
            SignupForm, "save", side_effect=IntegrityError("Outra causa")
        ):
            with self.assertRaises(IntegrityError):
                self.client.post(self.url, self.data)
        self.assertEqual(User.objects.count(), 0)


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class LoginAndLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            "leitor@example.com", PASSWORD, name="Leitor"
        )
        self.login_url = reverse("accounts:login")

    def test_login_accepts_email_in_different_case(self):
        response = self.client.post(
            self.login_url,
            {"username": "LEITOR@EXAMPLE.COM", "password": PASSWORD},
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(self.client.session[SESSION_KEY], str(self.user.pk))

    def test_wrong_password_and_unknown_account_do_not_create_session(self):
        for email in (self.user.email, "inexistente@example.com"):
            with self.subTest(email=email):
                response = self.client.post(
                    self.login_url, {"username": email, "password": "Errada!987"}
                )
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "E-mail ou senha inválidos.")
                self.assertNotIn(SESSION_KEY, self.client.session)
                self.assertEqual(User.objects.count(), 1)

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        response = self.client.post(
            self.login_url, {"username": self.user.email, "password": PASSWORD}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_login_does_not_redirect_to_external_host(self):
        response = self.client.post(
            self.login_url,
            {
                "username": self.user.email,
                "password": PASSWORD,
                "next": "https://site-externo.example/",
            },
        )
        self.assertRedirects(response, reverse("home"))

    def test_authenticated_user_is_redirected_from_login_to_home(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(self.login_url), reverse("home"))

    def test_home_displays_profile_after_login(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Leitor")
        self.assertNotContains(response, PASSWORD)

    def test_logout_requires_post_and_clears_session(self):
        self.client.force_login(self.user)
        url = reverse("accounts:logout")
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertIn(SESSION_KEY, self.client.session)
        self.assertRedirects(self.client.post(url), reverse("home"))
        self.assertNotIn(SESSION_KEY, self.client.session)


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class CsrfProtectionTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)

    def test_signup_without_csrf_is_rejected_without_creating_user(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "name": "Leitor",
                "email": "leitor@example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(User.objects.count(), 0)

    def test_signup_accepts_valid_csrf_token(self):
        url = reverse("accounts:signup")
        self.client.get(url)
        response = self.client.post(
            url,
            {
                "name": "Leitor",
                "email": "leitor@example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
                "csrfmiddlewaretoken": self.client.cookies["csrftoken"].value,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.count(), 1)

    def test_login_without_csrf_is_rejected(self):
        user = User.objects.create_user("leitor@example.com", PASSWORD)
        response = self.client.post(
            reverse("accounts:login"), {"username": user.email, "password": PASSWORD}
        )
        self.assertEqual(response.status_code, 403)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_logout_without_csrf_keeps_session(self):
        user = User.objects.create_user("leitor@example.com", PASSWORD)
        self.client.force_login(user)
        response = self.client.post(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 403)
        self.assertIn(SESSION_KEY, self.client.session)
