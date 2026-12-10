# Modelamientos

Un cuadernillo por modelo o familia de modelos, numerados a partir de `01`:

* `01_Modelo_Base.ipynb`: referencia, regresión lineal, Ridge y Lasso
* `02_Modelos_de_Arboles.ipynb`: árbol de decisión, Random Forest y Gradient Boosting, con ajuste de hiperparámetros (Optuna) y explicación del modelo (SHAP)
* `03_LightGBM.ipynb`: LightGBM por defecto y ajustado con Optuna
* `04_Red_Neuronal_MLP.ipynb`: red neuronal (MLP), con ajuste de la arquitectura y la regularización
* `05_Regresion_con_Interacciones.ipynb`: Ridge con interacciones entre pares de variables
* `06_Modelos_con_Variables_del_Colegio.ipynb`: Gradient Boosting y LightGBM ajustados con Optuna usando las variables del colegio (`cuadernillos/03`); guarda los parámetros en `parametros_colegio.json`
* `07_Comparacion_y_Seleccion.ipynb`: compara los modelos con un criterio definido de antemano, elige el modelo final y lo guarda en `modelo_final.joblib` (modelo, columnas y variables del colegio), para el despliegue
* `08_Evaluacion_Final.ipynb`: evaluación del modelo elegido en test (una sola vez), errores por grupos, explicación con SHAP y validación temporal

Los cuadernillos 01 a 05 usan `train.csv` y `train_escalado.csv`; el 06 y el 07 usan además `train_colegio.csv`, que crea `cuadernillos/03_Ingenieria_de_Variables.ipynb`. Todos usan solo `data/entrenamiento/` con validación cruzada (5 particiones, siempre las mismas). El test se reserva para la evaluación final.
Los modelos con regresión lineal o redes usan los archivos `*_escalado.csv`; los de árboles, `train.csv`.

## Resultados

Validación cruzada de 5 particiones con train (el test no se ha usado), de mejor a peor R²:

| Modelo | Cuadernillo | R² | MAE |
|---|---|---|---|
| LightGBM con variables del colegio (elegido) | 06 | 0,346 | 28,22 |
| Gradient Boosting con variables del colegio | 06 | 0,345 | 28,24 |
| LightGBM (Optuna), sin variables del colegio | 03 | 0,316 | 28,84 |
| Gradient Boosting (Optuna), sin variables del colegio | 02 | 0,315 | 28,85 |
| Gradient Boosting, sin ajustar | 02 | 0,305 | 29,09 |
| Hist Gradient Boosting | 02 | 0,303 | 29,09 |
| Red neuronal (ajustada) | 04 | 0,300 | 29,19 |
| Ridge con interacciones | 05 | 0,297 | 29,27 |
| Random Forest | 02 | 0,283 | 29,50 |
| Regresión lineal | 01 | 0,263 | 29,99 |
| Árbol de decisión (profundidad 6) | 02 | 0,246 | 30,36 |
| Referencia (promedio) | 01 | -0,001 | 35,29 |

* las variables del colegio (promedios por colegio calculados solo con train) son lo que más mejora el resultado: de 0,315 a 0,345; con colegios que el modelo no vio, de 0,237 a 0,267
* los dos modelos de boosting con esas variables quedan casi iguales (diferencia de 0,001, menor que la variación entre particiones de cerca de 0,013); se eligió LightGBM porque no gana en las 5 particiones y entrena unas 4 veces más rápido
* todos los modelos sobreestiman los puntajes bajos y subestiman los altos (cerca de 31 puntos), lo que sugiere que el límite está en la información de las variables y no en el tipo de modelo
* los R² de los modelos ajustados con Optuna están algo inflados por usar las mismas particiones para buscar y medir

Modelos que también se probaron y no se incluyen porque no mejoraron el resultado: XGBoost (0,315), CatBoost (0,316), Extra Trees (0,293), SVR (0,297), KNN (0,250) y un ensamble por apilado (0,314).

## Evaluación final (cuadernillo 08)

Modelo: LightGBM con variables del colegio, entrenado con todo train y evaluado una sola vez en test.

| Evaluación | R² | MAE | RMSE |
|---|---|---|---|
| Test | 0,378 | 28,36 | 35,23 |
| Test, referencia (promedio de train) | 0,000 | 36,35 | 44,67 |
| Validación cruzada en train | 0,346 | 28,22 | 35,33 |
| Validación temporal (años anteriores → 2022) | 0,301 | 31,18 | 38,76 |

* el R² de test tiene un intervalo de 0,35 a 0,40 (remuestreo); es parecido a la validación cruzada, sin señal de sobreajuste
* los errores son parecidos entre estratos, zonas y municipios (diferencias de pocos puntos); sigue sobreestimando los puntajes bajos y subestimando los altos (cerca de 32 puntos)
* las siete variables del colegio suman cerca del 29% de la importancia SHAP
* con años nuevos el desempeño baja (R² de 0,301), por lo que el resultado de test (partición aleatoria de todos los años) es optimista para años futuros

## Pendientes

* despliegue: el modelo necesita el código del colegio del estudiante y `resumen_colegios.csv`; guardar también los parámetros de imputación y escalado, y fijar las versiones de las librerías
* presentación con los resultados
