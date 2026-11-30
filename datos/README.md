# Datos utilizados por Materna

Las pruebas de inferencia usan perfiles ficticios y los modelos entregados. Para reproducir el entrenamiento local, coloca los archivos originales en `datos/dataset y cosas utiles/` con los nombres indicados. Las huellas identifican los archivos usados y permiten cotejar una descarga con el experimento. El repositorio y el ZIP de entrega enlazan a las fuentes originales y llevan las métricas agregadas.

| Cohorte y archivo | Uso en Materna | Fuente original |
| --- | --- | --- |
| Londres · `GDM Dataset.xlsx` | Seis entradas para los cuatro modelos activos. 18.856 registros de desarrollo y 4.634 de reserva histórica. | [Figshare, Jeyaparam y Agha-Jaffar](https://figshare.com/articles/dataset/GDM_Dataset_xlsx/21806472), [estudio](https://doi.org/10.1186/s12889-023-17261-8), [licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| India · `Gestational Diabetic Dat Set.xlsx` | Experimento corregido de siete entradas en 2.820 registros de desarrollo. Las 705 filas de la reserva consultada permanecen apartadas. | [Depósito en Kaggle](https://www.kaggle.com/datasets/sumathisanthosh/gestational-diabetes-mellitus-gdm-data-set), [publicación de origen](https://doi.org/10.32604/cmc.2021.017612) |
| PhysioNet · `visceral_fat.csv` | Experimento de 131 registros elegibles. Evaluación interna con validación cruzada anidada. | [PhysioNet v1.0.0 y condiciones de acceso](https://physionet.org/content/maternal-visceral-adipose/1.0.0/) |

| Archivo | SHA-256 |
| --- | --- |
| `GDM Dataset.xlsx` | `adae6a5c897e439b504fd24c0975c03f6c184a608f8ac1676daba2c5686d33a5` |
| `Gestational Diabetic Dat Set.xlsx` | `219dc849729d5d709289ce7bb3035f217b1b8380a2e9cec76d3b48facf50f3ec` |
| `visceral_fat.csv` | `2ffeff87063bb8bf4c46c7d1c16cf670d183e3873979cc38db3a9a8e958055c0` |

Las cohortes se ajustaron por separado. La validación, las variables y el tratamiento de cada conjunto están en el [plan de modelos](../docs/PLAN_MODELOS_IA.md) y el [resumen agregado](../modelos_ia/experimentos.json).
