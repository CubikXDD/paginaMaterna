# Evidencias de Materna

## Bagging de Random Forest

El entrenamiento define Random Forest en `candidatos()` y realiza el ajuste final en `ajustar_cohorte()` con los datos de desarrollo. La ficha usa el artefacto resultante de Londres. El código y el manifiesto permiten seguir su configuración y su huella. [Captura del código de entrenamiento](capturas/04-desarrollo-bagging.png), [definición de los modelos](https://github.com/CubikXDD/paginaMaterna/blob/main/aprendizaje/reentrenar.py#L66-L76), [ajuste final y guardado](https://github.com/CubikXDD/paginaMaterna/blob/main/aprendizaje/reentrenar.py#L187-L199), [manifiesto](../modelos_ia/manifiesto.json).

Se verificó el bosque de Londres v2 que usa Materna. La configuración de entrenamiento y el artefacto coinciden en `bootstrap=True` y 200 árboles. Cada árbol recibe una muestra distinta con reemplazo. En dos perfiles ficticios, el promedio de las salidas de los árboles reproduce la clase y el puntaje de Random Forest que entrega la ficha. [Captura de la verificación](capturas/01-bagging.png), [salida de la prueba](verificar_bagging.txt), [código de verificación](../scripts/verificar_bagging.py).

![Salida de la prueba de bagging y de los cuatro modelos con dos perfiles ficticios](capturas/01-bagging.png)

Para repetir la comprobación, ejecuta `python -m scripts.verificar_bagging` desde el proyecto con las dependencias instaladas. El comando usa el artefacto publicado y dos perfiles ficticios. [Abrir el cuaderno en Colab](https://colab.research.google.com/github/CubikXDD/paginaMaterna/blob/main/evidencias/verificar_bagging.ipynb).

## Pruebas de la web

- Ficha ficticia en el navegador con las cuatro clasificaciones y sus puntajes. [Captura en Materna](capturas/02-ficha-ia.png), [demo pública](https://cubikxdd.github.io/paginaMaterna/).
- Comprobación de configuración y suite de Django. [Captura de las pruebas](capturas/03-pruebas-django.png), [salida del resumen](pruebas_django.txt), [pruebas de la aplicación](../gestantes/).
