from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone


class RegistroGestante(models.Model):
    class Resultado(models.TextChoices):
        POSITIVO = "positivo", "Positivo"
        NEGATIVO = "negativo", "Negativo"

    class Etnia(models.TextChoices):
        BLANCA = "blanca", "Blanca"
        NO_BLANCA = "no_blanca", "No blanca"

    class Parto(models.TextChoices):
        VAGINAL = "vaginal", "Vaginal"
        CESAREA = "cesarea", "Cesárea"

    class PruebaGlucosa(models.TextChoices):
        AYUNAS = "ayunas", "Solo glucosa en ayunas"
        TTGO_75 = "ttgo_75", "Tolerancia oral a la glucosa de 75 g"

    class Evaluacion(models.TextChoices):
        POSITIVO = "positivo", "Positivo en los criterios evaluados"
        NEGATIVO = "negativo", "Negativo en la prueba de 75 g"
        REVISION = "revision", "Requiere evaluación médica"
        INCOMPLETO = "incompleto", "Información insuficiente"

    fecha_nacimiento = models.DateField("Fecha de nacimiento")
    edad_al_registro = models.PositiveSmallIntegerField(editable=False, default=0)
    etnia = models.CharField("Etnia", max_length=15, choices=Etnia.choices, blank=True)
    diabetes_previa = models.BooleanField("Diabetes previa", null=True, blank=True)
    semanas_actuales = models.PositiveSmallIntegerField("Semanas de gestación", validators=[MinValueValidator(1), MaxValueValidator(45)])
    dias_actuales = models.PositiveSmallIntegerField("Días adicionales", default=0, validators=[MaxValueValidator(6)])
    numero_embarazos = models.PositiveSmallIntegerField("Número de embarazos", null=True, blank=True, validators=[MinValueValidator(1)])
    edad_inicio_embarazo = models.PositiveSmallIntegerField("Edad al inicio del embarazo", null=True, blank=True, validators=[MinValueValidator(10), MaxValueValidator(60)])
    imc_primer_control = models.DecimalField("IMC del primer control", max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("10")), MaxValueValidator(Decimal("80"))])
    partos_previos = models.PositiveSmallIntegerField("Partos previos", null=True, blank=True, validators=[MaxValueValidator(24)])
    cesareas_previas = models.PositiveSmallIntegerField("Cesáreas previas", null=True, blank=True, validators=[MaxValueValidator(24)])
    semanas_primer_control = models.PositiveSmallIntegerField("Semanas del primer control", null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(45)])
    ia_detalle = models.JSONField(default=dict, blank=True, editable=False)
    ia_evaluada_en = models.DateTimeField(null=True, blank=True, editable=False)
    presion_diastolica = models.DecimalField("Presión diastólica promedio", max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    presion_sistolica = models.DecimalField("Presión sistólica promedio", max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    grasa_visceral = models.DecimalField("Grasa visceral / Armellini", max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    glucosa_ayunas = models.DecimalField("Primera glucosa en ayunas", max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    imc_pregestacional = models.DecimalField("IMC pregestacional", max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    hemoglobina = models.DecimalField("Hemoglobina", max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    hemoglobina_glicosilada = models.DecimalField("Hemoglobina glicosilada (HbA1c)", max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(100)])
    tipo_prueba_glucosa = models.CharField("Tipo de prueba de glucosa", max_length=12, choices=PruebaGlucosa.choices, blank=True)
    condiciones_prueba_confirmadas = models.BooleanField("Condiciones de la prueba", null=True, blank=True)
    semanas_prueba_glucosa = models.PositiveSmallIntegerField("Semanas de gestación al realizar la prueba", null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(45)])
    glucosa_1h = models.DecimalField("Glucosa a la hora (75 g)", max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    glucosa_2h = models.DecimalField("Glucosa a las dos horas (75 g)", max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.01"))])
    evaluacion_estado = models.CharField(max_length=12, choices=Evaluacion.choices, blank=True, default="", editable=False)
    evaluacion_detalle = models.JSONField(default=dict, blank=True, editable=False)
    evaluado_en = models.DateTimeField(null=True, blank=True, editable=False)
    semanas_nacimiento = models.PositiveSmallIntegerField("Semanas al nacimiento", null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(45)])
    dias_nacimiento = models.PositiveSmallIntegerField("Días adicionales al nacimiento", null=True, blank=True, validators=[MaxValueValidator(6)])
    tipo_parto = models.CharField("Tipo de parto", max_length=12, choices=Parto.choices, blank=True)
    peso_recien_nacido = models.PositiveIntegerField("Peso del recién nacido", null=True, blank=True, validators=[MinValueValidator(1)])
    diabetes_gestacional_confirmada = models.BooleanField("Diabetes gestacional registrada", null=True, blank=True)
    resultado_simulado = models.CharField("Resultado demostrativo", max_length=10, choices=Resultado.choices, blank=True, default="")
    referencia_demo = models.CharField(max_length=20, unique=True, null=True, blank=True, editable=False)
    creado_en = models.DateTimeField(default=timezone.now, editable=False)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-creado_en", "-pk"]
        verbose_name = "Registro de gestante"
        verbose_name_plural = "Registros de gestantes"

    @property
    def numero_paciente(self):
        return f"MAT-{self.pk:04d}" if self.pk else "Se asignará al guardar"

    @property
    def edad_gestacional(self):
        semana = "semana" if self.semanas_actuales == 1 else "semanas"
        dia = "día" if self.dias_actuales == 1 else "días"
        return f"{self.semanas_actuales} {semana} y {self.dias_actuales} {dia}"

    def save(self, *args, **kwargs):
        # La edad se mantiene referida a la fecha original de la ficha, también al editarla.
        fecha = timezone.localtime(self.creado_en).date()
        self.edad_al_registro = fecha.year - self.fecha_nacimiento.year - ((fecha.month, fecha.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.numero_paciente
