# Materna

Demostración académica de evaluación gestacional para GitHub Pages. Abre `index.html` en un navegador o visita [Materna](https://cubikxdd.github.io/paginaMaterna/). HTML, CSS y JavaScript con Bootstrap local. GitHub Actions publica el contenido de esta carpeta.

En **Evaluar un caso** se ingresan datos ficticios, se consulta la comparación educativa de laboratorio y, con las seis entradas completas y dentro del rango del entrenamiento, las cuatro clasificaciones de Londres. Los controles permiten corregir la ficha, imprimirla o comenzar otra. Recargar o cerrar la página descarta los datos. La edición pública funciona sin cuentas, historial de fichas ni base de datos.

## Fuentes y recursos

- La comparación aplica el protocolo fijo `oms2013-inmp2023-v1` con fines educativos. [OMS](https://www.who.int/tools/elena/interventions/assessment-methods-pregnancy), [INMP](https://www.inmp.gob.pe/uploads/RD_N%C2%B0_230-2023-DG-INMP-MINSA.pdf).
- Los parámetros de inferencia provienen de los modelos Materna de Londres v2. Incluyen coeficientes, árboles y centros ponderados de la SVM para las seis entradas completas. Cohorte publicada por Srirangan Jeyaparam y Rochan Agha-Jaffar (2023), *GDM Dataset.xlsx*. [Fuente de la cohorte](https://figshare.com/articles/dataset/GDM_Dataset_xlsx/21806472), [estudio](https://doi.org/10.1186/s12889-023-17261-8), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Modelos de IA** muestra métricas agregadas de Londres, India corregida y PhysioNet. La clasificación de las fichas usa Londres. La aplicación carece de validación clínica.
- Bootstrap 5.3.8 se distribuye con su [licencia MIT](assets/LICENSE-bootstrap.txt).
