from django.test import TestCase

from catalog.forms import BookForm


class BookFormUnitTests(TestCase):
    def test_form_valido_com_quantidade_um(self):
        form = BookForm(
            data={
                "title": "Iracema",
                "author": "José de Alencar",
                "total_copies": 1,
            }
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_recusa_quantidade_zero(self):
        form = BookForm(
            data={
                "title": "Livro Inválido",
                "author": "Autor",
                "total_copies": 0,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("total_copies", form.errors)

    def test_recusa_quantidade_negativa(self):
        form = BookForm(
            data={
                "title": "Livro Inválido",
                "author": "Autor",
                "total_copies": -2,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("total_copies", form.errors)

    def test_recusa_campos_obrigatorios_vazios(self):
        form = BookForm(data={"title": "", "author": "", "total_copies": 1})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)
        self.assertIn("author", form.errors)
