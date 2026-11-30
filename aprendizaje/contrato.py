"""Contrato compartido por entrenamiento y aplicación; sin dependencias científicas."""

ESQUEMA = "materna-ia-v1"
SEMILLA = 42
CARACTERISTICAS = (
    ("edad_inicio_embarazo", "Edad al inicio del embarazo", "AgeAtStartOfSpell", 10, 60),
    ("imc_primer_control", "IMC del primer control", "Body Mass Index at Booking", 10, 80),
    ("numero_embarazos", "Número de embarazos", "Gravida", 1, 25),
    ("partos_previos", "Partos previos", "Parity", 0, 24),
)
ESQUEMA_V2 = "materna-ia-v2"
CARACTERISTICAS_V2 = CARACTERISTICAS + (
    ("cesareas_previas", "Cesáreas previas", "No_Of_previous_Csections", 0, 24),
    ("semanas_primer_control", "Semanas del primer control", "Gestation at booking (Weeks)", 1, 45),
)
MODELOS = (
    ("regresion_logistica", "Regresión logística"),
    ("arbol_decision", "Árbol de decisión"),
    ("svm", "SVM"),
    ("random_forest", "Random Forest"),
)
FUENTE_URL = "https://doi.org/10.6084/m9.figshare.21806472"
ESTUDIO_URL = "https://doi.org/10.1186/s12889-023-17261-8"
LIMITACION = (
    "Resultado demostrativo de modelos académicos entrenados con una cohorte de Londres. "
    "La aplicación no tiene validación clínica: esta clasificación no confirma ni descarta "
    "diabetes y no estima una probabilidad personal."
)
