import os
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

from django.test import SimpleTestCase

SETTINGS_FILE = Path(__file__).resolve().parents[3] / "config" / "settings.py"


class DatabasePathTests(SimpleTestCase):
    def test_caminho_padrao_do_banco_e_db_sqlite3_na_raiz(self):
        with patch.dict(os.environ):
            os.environ.pop("DJANGO_SQLITE_PATH", None)
            config = run_path(str(SETTINGS_FILE))

        self.assertEqual(
            config["DATABASES"]["default"]["NAME"],
            str(config["BASE_DIR"] / "db.sqlite3"),
        )

    def test_variavel_de_ambiente_ajusta_o_caminho_do_banco(self):
        custom = "/app/data/db.sqlite3"
        with patch.dict(os.environ, {"DJANGO_SQLITE_PATH": custom}):
            config = run_path(str(SETTINGS_FILE))

        self.assertEqual(config["DATABASES"]["default"]["NAME"], custom)
