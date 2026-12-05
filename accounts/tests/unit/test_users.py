from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from accounts.models import User


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class UserManagerTests(SimpleTestCase):
    def test_create_user_normalizes_email_hashes_password_and_defaults_to_reader(self):
        with patch.object(User, "save") as save:
            user = User.objects.create_user(" Leitor@EXAMPLE.COM ", "Senha-Forte!78")
        save.assert_called_once()
        self.assertEqual(user.email, "leitor@example.com")
        self.assertTrue(user.check_password("Senha-Forte!78"))
        self.assertNotEqual(user.password, "Senha-Forte!78")
        self.assertEqual(user.role, User.Role.READER)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.is_staff)

    def test_missing_email_is_rejected_before_save(self):
        for email in (None, "", "   "):
            with self.subTest(email=email), patch.object(User, "save") as save:
                with self.assertRaisesMessage(ValueError, "Informe um e-mail"):
                    User.objects.create_user(email, "Senha-Forte!78")
                save.assert_not_called()

    def test_user_without_password_cannot_authenticate_by_password(self):
        with patch.object(User, "save"):
            user = User.objects.create_user("leitor@example.com")
        self.assertFalse(user.has_usable_password())

    def test_superuser_defaults_to_librarian_and_has_privileges(self):
        with patch.object(User, "save"):
            user = User.objects.create_superuser("admin@example.com", "Senha-Forte!78")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, User.Role.LIBRARIAN)

    def test_superuser_cannot_disable_required_privileges(self):
        for field in ("is_staff", "is_superuser"):
            with self.subTest(field=field), patch.object(User, "save") as save:
                with self.assertRaises(ValueError):
                    User.objects.create_superuser(
                        "admin@example.com", "Senha-Forte!78", **{field: False}
                    )
                save.assert_not_called()

    def test_natural_key_lookup_ignores_case_and_surrounding_whitespace(self):
        manager = User.objects
        with patch.object(manager, "get") as get:
            manager.get_by_natural_key(" LEITOR@example.com ")
        get.assert_called_once_with(email__iexact="LEITOR@example.com")

    def test_user_display_names_and_empty_name_fallback(self):
        user = User(email="leitor@example.com", name="José Júnior")
        self.assertEqual(str(user), "leitor@example.com")
        self.assertEqual(user.get_full_name(), "José Júnior")
        self.assertEqual(user.get_short_name(), "José")
        user.name = "  "
        self.assertEqual(user.get_short_name(), "leitor@example.com")
