"""Comparación educativa de resultados de laboratorio; no estima probabilidades.

Referencias y límites: docs/CRITERIOS_Y_FUENTES.md.
No usa el número de ficha, estadísticas de pacientes ni diagnósticos como entradas.
"""
from decimal import Decimal

from django.utils import timezone

from .models import RegistroGestante


VERSION = "oms2013-inmp2023-v1"
FUENTES = [
    {"nombre": "OMS: criterios de hiperglucemia en el embarazo", "url": "https://www.who.int/tools/elena/interventions/assessment-methods-pregnancy"},
    {"nombre": "INMP Perú: guía de diabetes en el embarazo, 2023", "url": "https://www.inmp.gob.pe/uploads/RD_N%C2%B0_230-2023-DG-INMP-MINSA.pdf"},
]


def evaluar_registro(registro):
    """Devuelve un estado y su justificación sin modificar el registro."""
    Estado = RegistroGestante.Evaluacion
    Prueba = RegistroGestante.PruebaGlucosa

    def salida(estado, titulo, explicacion, hallazgos=None, faltantes=None):
        return estado, {
            "version": VERSION, "titulo": titulo, "explicacion": explicacion,
            "hallazgos": hallazgos or [], "faltantes": faltantes or [],
            "fuentes": FUENTES,
        }

    if registro.diabetes_previa is True:
        return salida(Estado.REVISION, "Antecedente de diabetes: requiere evaluación médica",
                      "Se registró diabetes previa al embarazo. Esta comparación no clasifica ese antecedente como diabetes gestacional.")

    faltantes = []
    if not registro.tipo_prueba_glucosa:
        faltantes.append("Especificar el tipo de prueba de glucosa del informe.")
    if registro.condiciones_prueba_confirmadas is not True:
        faltantes.append("Confirmar plasma venoso, ayuno de al menos 8 horas y muestra durante este embarazo.")
    if registro.semanas_prueba_glucosa is None:
        faltantes.append("Registrar las semanas de gestación al realizar la prueba.")
    if faltantes:
        return salida(Estado.INCOMPLETO, "Información insuficiente para comparar",
                      "Falta el contexto del laboratorio. No se asigna un positivo o negativo sin conocer las condiciones de la muestra.", faltantes=faltantes)

    ayunas = registro.glucosa_ayunas
    una_hora = registro.glucosa_1h if registro.tipo_prueba_glucosa == Prueba.TTGO_75 else None
    dos_horas = registro.glucosa_2h if registro.tipo_prueba_glucosa == Prueba.TTGO_75 else None

    # Primero se separan los valores que requieren evaluar diabetes en el embarazo.
    elevados = []
    if ayunas is not None and ayunas >= Decimal("126"):
        elevados.append(f"Glucosa en ayunas: {ayunas} mg/dL; referencia de revisión: 126 mg/dL o más.")
    if dos_horas is not None and dos_horas >= Decimal("200"):
        elevados.append(f"Glucosa a las dos horas: {dos_horas} mg/dL; referencia de revisión: 200 mg/dL o más.")
    if elevados:
        return salida(Estado.REVISION, "Glucosa elevada: requiere evaluación médica",
                      "Estos valores requieren valorar diabetes en el embarazo. No se clasifican aquí como un simple positivo de diabetes gestacional.", elevados)

    if registro.tipo_prueba_glucosa == Prueba.TTGO_75 and not 24 <= registro.semanas_prueba_glucosa <= 28:
        return salida(Estado.REVISION, "Prueba fuera del intervalo de esta comparación",
                      "El recorrido de tolerancia oral de 75 g de esta aplicación se limita a las semanas 24 a 28. La interpretación de una prueba fuera de ese intervalo corresponde al equipo de salud.")

    if registro.diabetes_previa is None:
        return salida(Estado.INCOMPLETO, "Falta el antecedente de diabetes",
                      "Registra si existía diabetes antes del embarazo. No se presume que un antecedente desconocido sea negativo.",
                      faltantes=["Completar el campo Diabetes previa."])

    hallazgos = []
    if ayunas is not None and ayunas >= Decimal("92"):
        hallazgos.append(f"Glucosa en ayunas: {ayunas} mg/dL; intervalo de referencia: desde 92 y por debajo de 126 mg/dL.")
    if una_hora is not None and una_hora >= Decimal("180"):
        hallazgos.append(f"Glucosa a la hora: {una_hora} mg/dL; umbral de referencia: 180 mg/dL.")
    if dos_horas is not None and dos_horas >= Decimal("153"):
        hallazgos.append(f"Glucosa a las dos horas: {dos_horas} mg/dL; intervalo de referencia: desde 153 y por debajo de 200 mg/dL.")
    if hallazgos:
        return salida(Estado.POSITIVO, "Positivo en los criterios evaluados",
                      "Se encontró al menos un valor que alcanza los criterios de referencia para diabetes gestacional. Es una comparación orientativa que requiere revisión profesional, no un diagnóstico emitido por la aplicación.", hallazgos)

    if registro.tipo_prueba_glucosa == Prueba.AYUNAS:
        if ayunas is None:
            return salida(Estado.INCOMPLETO, "Falta el valor de glucosa en ayunas",
                          "No se puede comparar una medición que no está registrada.",
                          faltantes=["Registrar la glucosa en ayunas del informe, en mg/dL."])
        return salida(Estado.INCOMPLETO, "La glucosa en ayunas no permite descartar diabetes gestacional",
                      "Un valor en ayunas inferior a 92 mg/dL no basta para emitir un negativo de la prueba completa.",
                      hallazgos=[f"Glucosa en ayunas: {ayunas} mg/dL."] if ayunas is not None else [],
                      faltantes=["Completar con el equipo de salud la evaluación indicada; para comparar una TTGO de 75 g se necesitan sus tres valores."])

    faltantes = [nombre for valor, nombre in (
        (ayunas, "Glucosa en ayunas de la prueba de 75 g."),
        (una_hora, "Glucosa a la hora de la misma prueba de 75 g."),
        (dos_horas, "Glucosa a las dos horas de la misma prueba de 75 g."),
    ) if valor is None]
    if faltantes:
        return salida(Estado.INCOMPLETO, "Prueba de 75 g incompleta",
                      "Los valores disponibles no alcanzan los umbrales, pero faltan muestras. No se emite un negativo con una prueba incompleta.", faltantes=faltantes)

    return salida(Estado.NEGATIVO, "Negativo en la prueba de 75 g ingresada",
                  "Los tres valores están por debajo de los umbrales de esta comparación. Se refiere únicamente a la prueba registrada; no sustituye una valoración ni revoca un diagnóstico clínico.",
                  [f"Ayunas: {ayunas} < 92 mg/dL.", f"Una hora: {una_hora} < 180 mg/dL.", f"Dos horas: {dos_horas} < 153 mg/dL."])


def actualizar_evaluacion(registro):
    registro.evaluacion_estado, registro.evaluacion_detalle = evaluar_registro(registro)
    registro.evaluado_en = timezone.now()
    registro.save(update_fields=["evaluacion_estado", "evaluacion_detalle", "evaluado_en"])
