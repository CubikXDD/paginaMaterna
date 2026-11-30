from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from aprendizaje.contrato import CARACTERISTICAS_V2
from .forms import RegistroForm
from .models import RegistroGestante
from .evaluacion import actualizar_evaluacion
from .ia import actualizar_ia, informe_para_web

def inicio(request):
    records = RegistroGestante.objects.all()
    return render(request, "gestantes/inicio.html", {"active": "inicio", "total": records.count(), "resultados": records.exclude(evaluacion_estado="").count()})

def registro(request, pk=None):
    instance = get_object_or_404(RegistroGestante, pk=pk) if pk else None
    form = RegistroForm(request.POST if request.method == "POST" else None, instance=instance, initial={"dias_actuales": 0} if not instance else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            obj = form.save()
            actualizar_evaluacion(obj)
            actualizar_ia(obj)
        messages.success(request, "Cambios guardados correctamente." if instance else "Registro guardado correctamente.")
        return redirect("ficha", pk=obj.pk)
    groups = [
        {"number": "01", "title": "Datos de la gestante", "description": "La fecha de nacimiento permite calcular la edad. La gestación actual ayuda a comprobar las fechas de las pruebas.", "fields": [form[x] for x in ["fecha_nacimiento", "semanas_actuales", "dias_actuales"]]},
        {"number": "02", "title": "Antecedentes y primer control · IA", "description": "Estos datos permiten consultar los cuatro modelos entrenados. Si faltan, puedes guardar la ficha y completarlos después.", "fields": [form[x] for x in ["diabetes_previa", "numero_embarazos", "edad_inicio_embarazo", "imc_primer_control", "partos_previos", "cesareas_previas", "semanas_primer_control"]]},
        {"number": "03", "title": "Prueba de glucosa · Laboratorio", "description": "Estos valores se comparan con los criterios de laboratorio. Copia el informe y su contexto; para la prueba de 75 g, usa las tres muestras de la misma prueba.", "fields": [form[x] for x in ["tipo_prueba_glucosa", "semanas_prueba_glucosa", "condiciones_prueba_confirmadas", "glucosa_ayunas", "glucosa_1h", "glucosa_2h"]]},
    ]
    units = {"imc_primer_control": "kg/m²", "edad_inicio_embarazo": "años", "glucosa_ayunas": "mg/dL", "glucosa_1h": "mg/dL", "glucosa_2h": "mg/dL"}
    for group in groups:
        group["fields"] = [{"field": f, "unit": units.get(f.name)} for f in group["fields"]]
    return render(request, "gestantes/registro.html", {"active": "registro", "form": form, "groups": groups, "instance": instance, "diagnostico_open": bool(instance and instance.diabetes_gestacional_confirmada is not None) or bool(form["diabetes_gestacional_confirmada"].errors)})

def ficha(request, pk):
    obj = get_object_or_404(RegistroGestante, pk=pk)
    def valor(v, unit=""):
        return "No registrado" if v is None or v == "" else f"{v}{' ' + unit if unit else ''}"
    def si_no(v):
        return "No registrado" if v is None else "Sí" if v else "No"
    groups = [
        ("Datos generales", [("Número de paciente", obj.numero_paciente), ("Fecha de nacimiento", obj.fecha_nacimiento.strftime("%d/%m/%Y")), ("Edad al registro", f"{obj.edad_al_registro} años")]),
        ("Embarazo y antecedentes", [("Edad gestacional actual", obj.edad_gestacional), ("Número de embarazos", valor(obj.numero_embarazos)), ("Diabetes previa", si_no(obj.diabetes_previa))]),
        ("Primer control · Entradas de IA", [("Edad al inicio del embarazo", valor(obj.edad_inicio_embarazo, "años")), ("IMC del primer control", valor(obj.imc_primer_control, "kg/m²")), ("Partos previos", valor(obj.partos_previos)), ("Cesáreas previas", valor(obj.cesareas_previas)), ("Semanas del primer control", valor(obj.semanas_primer_control))]),
        ("Prueba de glucosa", [("Tipo de prueba", obj.get_tipo_prueba_glucosa_display() or "No registrado"), ("Semanas al realizar la prueba", valor(obj.semanas_prueba_glucosa)), ("Condiciones de laboratorio confirmadas", si_no(obj.condiciones_prueba_confirmadas)), ("Glucosa en ayunas", valor(obj.glucosa_ayunas, "mg/dL")), ("Glucosa a la hora (75 g)", valor(obj.glucosa_1h, "mg/dL")), ("Glucosa a las dos horas (75 g)", valor(obj.glucosa_2h, "mg/dL"))]),
        ("Diagnóstico médico registrado", [("Diabetes gestacional diagnosticada", si_no(obj.diabetes_gestacional_confirmada))]),
    ]
    anteriores = [("Etnia registrada anteriormente", obj.get_etnia_display()),
        ("Presión sistólica", valor(obj.presion_sistolica, "mmHg") if obj.presion_sistolica is not None else ""),
        ("Presión diastólica", valor(obj.presion_diastolica, "mmHg") if obj.presion_diastolica is not None else ""),
        ("Grasa visceral", valor(obj.grasa_visceral, "mm") if obj.grasa_visceral is not None else ""),
        ("IMC pregestacional", valor(obj.imc_pregestacional, "kg/m²") if obj.imc_pregestacional is not None else ""),
        ("Hemoglobina", valor(obj.hemoglobina, "g/dL") if obj.hemoglobina is not None else ""),
        ("HbA1c", valor(obj.hemoglobina_glicosilada, "%") if obj.hemoglobina_glicosilada is not None else ""),
        ("Gestación al nacimiento", f"{obj.semanas_nacimiento} semanas y {obj.dias_nacimiento or 0} días" if obj.semanas_nacimiento is not None else ""),
        ("Días al nacimiento registrados", str(obj.dias_nacimiento) if obj.semanas_nacimiento is None and obj.dias_nacimiento is not None else ""),
        ("Tipo de parto", obj.get_tipo_parto_display()),
        ("Peso del recién nacido", valor(obj.peso_recien_nacido, "g") if obj.peso_recien_nacido is not None else "")]
    context = {
        "active": "registros", "registro": obj, "groups": groups,
        "datos_anteriores": [(label, value) for label, value in anteriores if value],
    }
    if obj.ia_detalle.get("estado") == "evaluado":
        modelos = obj.ia_detalle["modelos"]
        entradas = obj.ia_detalle.get("entradas", {})
        con_gdm = sum(modelo["clase"] == 1 for modelo in modelos)
        context.update(
            ia_con_gdm=con_gdm,
            ia_sin_gdm=len(modelos) - con_gdm,
            ia_entradas=[(label, entradas[key]) for key, label, *_ in CARACTERISTICAS_V2 if key in entradas],
        )
    return render(request, "gestantes/ficha.html", context)

def listado(request):
    records = RegistroGestante.objects.all()
    q = request.GET.get("q", "").strip()[:60]
    if q:
        number = q.upper().removeprefix("MAT-")
        records = records.filter(pk=int(number)) if number.isdigit() and len(number) < 12 else records.none()
    page = Paginator(records, 10).get_page(request.GET.get("page"))
    return render(request, "gestantes/listado.html", {"active": "registros", "page_obj": page, "q": q, "total": RegistroGestante.objects.count()})


def modelos_ia(request):
    return render(request, "gestantes/modelos.html", {"active": "modelos", **informe_para_web()})
