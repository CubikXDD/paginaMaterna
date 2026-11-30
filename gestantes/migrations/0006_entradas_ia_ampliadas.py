from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("gestantes", "0005_modelos_ia")]
    operations = [
        migrations.AddField(model_name="registrogestante", name="cesareas_previas",
            field=models.PositiveSmallIntegerField("Cesáreas previas", blank=True, null=True, validators=[MaxValueValidator(24)])),
        migrations.AddField(model_name="registrogestante", name="semanas_primer_control",
            field=models.PositiveSmallIntegerField("Semanas del primer control", blank=True, null=True, validators=[MinValueValidator(1), MaxValueValidator(45)])),
    ]
