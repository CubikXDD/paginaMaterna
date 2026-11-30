# Acceso del equipo y campos de la ficha · v1.8

Ampliación solicitada el 8 de noviembre de 2026: crear cuentas propias, retirar etnia y simplificar mediciones/seguimiento que no participan en las evaluaciones actuales. No se cambian ni reentrenan los modelos.

## Cuentas propias

En el acceso, pulsar Crear cuenta. Se solicitan usuario, nombre para mostrar, contraseña y confirmación. Se validan duplicados incluso si solo cambia mayúscula/minúscula, contraseñas débiles y coincidencia de confirmación. Django guarda un hash y abre sesión al completar el alta. Ningún parámetro del formulario puede conceder staff/superusuario.

Todas las cuentas son del equipo y comparten las fichas. No se crean perfiles de pacientes ni se publica el servicio. Continúa enlazado a 127.0.0.1. Investigador y revisor siguen como accesos de prueba en un desplegable del login; la configuración/inicio no restablece sus contraseñas ni sus datos.

Arriba a la derecha, Mi cuenta permite editar el nombre. Cambiar contraseña exige la actual y dos copias de la nueva, con validadores de Django. Se mantiene la sesión que realizó el cambio. Sin servicio de correo ni recuperación por email. Para recuperación local por el responsable de esta PC: `.venv\Scripts\python.exe manage.py changepassword nombre_de_usuario`.

Rutas: `/acceso/`, `/crear-cuenta/`, `/cuenta/`, `/cuenta/contrasena/`, `/salir/`. Login y alta son públicos; el resto requiere sesión. Logout solo POST con CSRF. El nombre se edita exclusivamente sobre `request.user`; no se puede seleccionar otra cuenta mediante un ID enviado por POST.

Código: `gestantes/acceso.py`, `materna/urls.py`, `templates/registration/`. Se usan AuthenticationForm, UserCreationForm y PasswordChangeForm de Django; no se implementan contraseñas propias. Referencias: [autenticación](https://docs.djangoproject.com/en/5.2/topics/auth/default/) y [gestión de contraseñas](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/).

## Formulario simplificado

| Sección | Datos y propósito |
| --- | --- |
| Datos de la gestante | Nacimiento para calcular edad; semanas y días actuales para el contexto y coherencia temporal. |
| Antecedentes y primer control · IA | Diabetes previa y seis entradas del contrato Londres: edad inicial, IMC del primer control, embarazos, partos previos, cesáreas previas y semanas del primer control. |
| Prueba de glucosa · Laboratorio | Tipo de prueba, condiciones, semana y muestras de glucosa. Alimentan la comparación por criterios, separada de IA. |
| Diagnóstico médico conocido | Opcional, solo si se conoce el diagnóstico del equipo de salud. Se almacena como referencia; no fuerza ni modifica resultados calculados. |

Retirados de la captura: etnia, presiones sistólica/diastólica, grasa visceral, IMC pregestacional, hemoglobina, HbA1c, semanas/días al nacimiento, tipo de parto y peso del recién nacido. Algunos existen en cohortes experimentales, pero no alimentan los cuatro modelos activos ni los criterios de laboratorio.

Las columnas y valores históricos permanecen en SQLite. En las fichas anteriores, solo los valores conocidos se presentan en Información conservada de versiones anteriores. No se recopilan esos datos en fichas nuevas ni se aceptan por POST, aunque alguien manipule el formulario. `RegistroForm.Meta.fields` declara explícitamente las entradas permitidas. Al editar, Django conserva los campos excluidos de la instancia. No se requieren migraciones porque no se elimina ninguna columna.

Los resultados continúan separados en `ia_detalle`, criterios de laboratorio y diagnóstico clínico. Consultar no recalcula. Las entradas que faltan se explican sin generar negativos.

## Verificación

Pasaron 83 pruebas sintéticas: alta/hash/sesión, duplicados, contraseña/confirmación, CSRF, privilegios, nombre de la cuenta actual, cambio de clave, conservación de campos retirados, criterios e IA. No se usan cohortes originales como tests.

Se verificaron en el navegador el acceso, formulario de alta, login con la cuenta predefinida, Mi cuenta, pantalla de cambio de contraseña y registro simplificado. No se cambiaron contraseñas ni se crearon cuentas/fichas mediante el navegador. Los estilos llevan `?v=1.8` para evitar caché de la versión anterior. Tras modificar plantillas con el servidor `--noreload`, se reinició el iniciador.

Se compararon las diez fichas previas columna por columna: intactas. Las dos cuentas previas conservan nombre, clave y permisos; el último acceso puede actualizarse por las comprobaciones de login. El manifiesto de modelos mantiene el mismo SHA-256. Respaldo en `.qa/antes_cuentas_formulario/`; capturas y logs en `.qa/`, excluidos del ZIP.

Se verificó también una copia limpia del paquete con base nueva usando el entorno Python existente: alta y sesión con CSRF, ficha ficticia con los cuatro modelos reales, nombre/cambio de clave, logout y nuevo login. Todas las escrituras de QA se revirtieron. No hubo instalación nueva ni descargas; las dependencias/configuración se conservan. La aplicación principal sigue activa para el usuario.
