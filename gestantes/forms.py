from django import forms
from django.utils import timezone
from .models import RegistroGestante

def booleano(value):
    return value in (True, "True", "1")

class RegistroForm(forms.ModelForm):
    diabetes_previa = forms.TypedChoiceField(label="Diabetes previa", choices=[("", "No registrado"), ("0", "No"), ("1", "Sí")], coerce=booleano, empty_value=None, required=False)
    diabetes_gestacional_confirmada = forms.TypedChoiceField(label="Diabetes gestacional diagnosticada", choices=[("", "No registrado"), ("0", "No"), ("1", "Sí")], coerce=booleano, empty_value=None, required=False, help_text="Completa solo si conoces el diagnóstico del equipo de salud. Se guarda como referencia y no modifica las predicciones ni la comparación de laboratorio.")
    condiciones_prueba_confirmadas = forms.TypedChoiceField(
        label="Condiciones de la prueba", choices=[("", "No confirmado"), ("1", "Confirmadas"), ("0", "No se cumplen")],
        coerce=booleano, empty_value=None, required=False,
        help_text="Confirma solo si es un informe de laboratorio de plasma venoso, con al menos 8 horas de ayuno, tomado durante este embarazo. Para la tolerancia oral, los valores deben corresponder a la misma prueba de 75 g; no a un glucómetro doméstico ni a pruebas de 50 o 100 g.",
    )

    class Meta:
        model = RegistroGestante
        # Lista explícita: los datos retirados no se aceptan ni siquiera por POST.
        # Al editar, sus valores anteriores permanecen intactos en la instancia.
        fields = (
            "fecha_nacimiento", "semanas_actuales", "dias_actuales", "diabetes_previa",
            "numero_embarazos", "edad_inicio_embarazo", "imc_primer_control", "partos_previos",
            "cesareas_previas", "semanas_primer_control", "tipo_prueba_glucosa",
            "semanas_prueba_glucosa", "condiciones_prueba_confirmadas", "glucosa_ayunas",
            "glucosa_1h", "glucosa_2h", "diabetes_gestacional_confirmada",
        )
        widgets = {"fecha_nacimiento": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}
        help_texts = {
            "edad_inicio_embarazo": "Años cumplidos al inicio de este embarazo; puede diferir de la edad actual. Entrada de los modelos académicos.",
            "imc_primer_control": "IMC registrado en el primer control prenatal, en kg/m². No se supone igual al IMC pregestacional.",
            "partos_previos": "Partos anteriores a este embarazo. Cero es un valor válido; no equivale al número de embarazos.",
            "cesareas_previas": "Cesáreas anteriores a este embarazo. Cero es válido; no puede superar los partos previos.",
            "semanas_primer_control": "Semanas completas al primer control prenatal; no corresponde a la semana actual ni a la prueba de glucosa.",
            "numero_embarazos": "Incluye el embarazo actual. También se utiliza en los modelos académicos.",
            "tipo_prueba_glucosa": "Selecciona el tipo indicado en el informe. Si no lo conoces, déjalo sin especificar.",
            "semanas_prueba_glucosa": "Edad gestacional en la fecha de la muestra; puede ser distinta de la actual.",
            "glucosa_1h": "Solo para la prueba de tolerancia oral de 75 g.",
            "glucosa_2h": "Solo para la prueba de tolerancia oral de 75 g.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha_nacimiento"].widget.attrs["max"] = timezone.localdate().isoformat()
        self.fields["glucosa_ayunas"].label = "Glucosa en ayunas"
        self.fields["glucosa_ayunas"].help_text = "En una prueba de 75 g, ingresa aquí la muestra en ayunas de esa misma prueba, en mg/dL."
        for name in ("diabetes_previa", "diabetes_gestacional_confirmada", "condiciones_prueba_confirmadas"):
            if self.instance.pk:
                v = getattr(self.instance, name)
                self.initial[name] = "" if v is None else "1" if v else "0"
            elif name in self.initial:
                v = self.initial[name]
                self.initial[name] = "" if v is None else "1" if booleano(v) else "0"
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs["aria-describedby"] = f"id_{name}_help"
            if isinstance(field, forms.DecimalField):
                field.widget.attrs.update({"step": "0.01", "inputmode": "decimal", "placeholder": "Sin dato"})
            if isinstance(field, forms.IntegerField):
                field.widget.attrs.update({"step": "1", "inputmode": "numeric"})
            if self.is_bound and name in self.errors:
                field.widget.attrs["class"] += " is-invalid"
                field.widget.attrs["aria-invalid"] = "true"

    def clean_fecha_nacimiento(self):
        value = self.cleaned_data["fecha_nacimiento"]
        reference = timezone.localtime(self.instance.creado_en).date() if self.instance.pk else timezone.localdate()
        if value > reference:
            raise forms.ValidationError("La fecha de nacimiento debe ser anterior o igual a la fecha del registro.")
        return value

    def clean(self):
        data = super().clean()
        previos, embarazos = data.get("partos_previos"), data.get("numero_embarazos")
        if previos is not None and embarazos is not None and previos >= embarazos:
            self.add_error("partos_previos", "Los partos previos deben ser menos que el total de embarazos, incluido el actual.")
        cesareas = data.get("cesareas_previas")
        if cesareas is not None and previos is not None and cesareas > previos:
            self.add_error("cesareas_previas", "Las cesáreas previas no pueden superar los partos previos.")
        primer_control, actual = data.get("semanas_primer_control"), data.get("semanas_actuales")
        if primer_control is not None and actual is not None and primer_control > actual:
            self.add_error("semanas_primer_control", "El primer control no puede ser posterior a la gestación actual.")
        edad_inicio, nacimiento = data.get("edad_inicio_embarazo"), data.get("fecha_nacimiento")
        if edad_inicio is not None and nacimiento is not None:
            reference = timezone.localtime(self.instance.creado_en).date() if self.instance.pk else timezone.localdate()
            edad = reference.year - nacimiento.year - ((reference.month, reference.day) < (nacimiento.month, nacimiento.day))
            if edad_inicio > edad or edad_inicio < edad - 1:
                self.add_error("edad_inicio_embarazo", "Revisa la edad al inicio del embarazo y la fecha de nacimiento: deben corresponder al mismo embarazo.")
        test_weeks = data.get("semanas_prueba_glucosa")
        if test_weeks is not None and data.get("semanas_actuales") is not None and test_weeks > data["semanas_actuales"]:
            self.add_error("semanas_prueba_glucosa", "La prueba no puede corresponder a una semana posterior a la gestación actual.")
        if data.get("tipo_prueba_glucosa") != RegistroGestante.PruebaGlucosa.TTGO_75:
            for name in ("glucosa_1h", "glucosa_2h"):
                if data.get(name) is not None:
                    self.add_error(name, "Selecciona la prueba de tolerancia oral de 75 g para registrar este valor.")
        return data
