from django.db import migrations


def adopt_legacy_columns(apps, schema_editor):
    """Conserva os dados de instalações da branch anterior de H4/H5."""
    connection = schema_editor.connection
    with connection.cursor() as cursor:
        description = connection.introspection.get_table_description(
            cursor, "loans_loan"
        )
    columns = {field.name for field in description}
    quote = connection.ops.quote_name
    for old, new in (("borrowed_on", "loaned_at"), ("returned_on", "returned_at")):
        if old in columns and new in columns:
            raise RuntimeError(f"Colunas duplicadas em loans_loan: {old} e {new}.")
        if old in columns:
            schema_editor.execute(
                f"ALTER TABLE {quote('loans_loan')} "
                f"RENAME COLUMN {quote(old)} TO {quote(new)}"
            )
            columns.remove(old)
            columns.add(new)
        elif new not in columns:
            raise RuntimeError(f"Coluna esperada não encontrada em loans_loan: {new}.")


class Migration(migrations.Migration):
    dependencies = [("loans", "0001_initial")]
    operations = [
        migrations.RunPython(
            adopt_legacy_columns, reverse_code=migrations.RunPython.noop
        )
    ]
