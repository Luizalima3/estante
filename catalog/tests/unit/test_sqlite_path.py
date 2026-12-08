from pathlib import Path

from django.test import SimpleTestCase


class DatabasePathTests(SimpleTestCase):
    def test_caminho_padrao_do_banco_e_db_sqlite3_na_raiz(self):
        # O runner de testes troca NAME pelo banco em memória; recarregar o
        # módulo devolve o valor declarado em config/settings.py.
        import importlib

        from config import settings as settings_module

        reloaded = importlib.reload(settings_module)
        self.assertEqual(
            reloaded.DATABASES["default"]["NAME"],
            str(Path(reloaded.BASE_DIR) / "db.sqlite3"),
        )

    def test_variavel_de_ambiente_ajusta_o_caminho_do_banco(self):
        import importlib
        import os

        from config import settings as settings_module

        custom = "/app/data/db.sqlite3"
        os.environ["DJANGO_SQLITE_PATH"] = custom
        try:
            reloaded = importlib.reload(settings_module)
            self.assertEqual(reloaded.DATABASES["default"]["NAME"], custom)
        finally:
            del os.environ["DJANGO_SQLITE_PATH"]
            importlib.reload(settings_module)
