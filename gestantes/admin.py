from django.contrib import admin
from .models import RegistroGestante

@admin.register(RegistroGestante)
class RegistroAdmin(admin.ModelAdmin):
    list_display = ["numero_paciente", "edad_al_registro", "evaluacion_estado", "creado_en"]
    readonly_fields = ["edad_al_registro", "resultado_simulado", "referencia_demo", "evaluacion_estado", "evaluacion_detalle", "evaluado_en", "creado_en", "actualizado_en"]

    def save_model(self, request, obj, form, change):
        from .evaluacion import actualizar_evaluacion
        super().save_model(request, obj, form, change)
        actualizar_evaluacion(obj)
