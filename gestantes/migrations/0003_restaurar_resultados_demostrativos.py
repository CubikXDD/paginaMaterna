from django.db import migrations, models


def completar_resultados_pendientes(apps, schema_editor):
    Registro = apps.get_model("gestantes", "RegistroGestante")
    records = Registro.objects.using(schema_editor.connection.alias)
    for pk in records.filter(resultado_simulado="").values_list("pk", flat=True).iterator():
        # Regla de demostración versionada; no utiliza datos clínicos.
        records.filter(pk=pk, resultado_simulado="").update(
            resultado_simulado="positivo" if pk % 2 else "negativo"
        )


class Migration(migrations.Migration):
    dependencies = [
        ("gestantes", "0002_alter_registrogestante_resultado_simulado"),
    ]

    operations = [
        migrations.AlterField(
            model_name="registrogestante",
            name="resultado_simulado",
            field=models.CharField(
                "Resultado demostrativo", max_length=10,
                choices=[("positivo", "Positivo"), ("negativo", "Negativo")],
                blank=True, default="",
            ),
        ),
        # No se borran resultados al revertir esta migración.
        migrations.RunPython(completar_resultados_pendientes, migrations.RunPython.noop),
    ]
