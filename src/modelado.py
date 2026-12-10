"""
modelado.py
===========
Funciones para entrenar, validar y comparar modelos de regresión.

Todas las comparaciones se hacen con validación cruzada dentro de train; el
conjunto de test no se toca hasta la evaluación final.
"""

from typing import Callable

import numpy as np
import optuna
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold, cross_validate, cross_val_predict

from .preparacion import CARPETA_ENTRENAMIENTO, OBJETIVO

SEMILLA = 42
METRICAS = {"R2": "r2", "MAE": "neg_mean_absolute_error", "RMSE": "neg_root_mean_squared_error"}

# Mejores hiperparámetros del Gradient Boosting encontrados con Optuna (02_Modelos_de_Arboles)
PARAMETROS_GB_OPTUNA = {
    "n_estimators": 450, "learning_rate": 0.0250676, "max_depth": 4,
    "subsample": 0.7018805, "min_samples_leaf": 13, "max_features": 0.4700964,
}


def cargar_train(escalado: bool = False) -> tuple[pd.DataFrame, pd.Series]:
    """Carga X e y de entrenamiento (con o sin escalar)."""
    archivo = "train_escalado.csv" if escalado else "train.csv"
    tabla = pd.read_csv(CARPETA_ENTRENAMIENTO / archivo, encoding="utf-8-sig")
    return tabla.drop(columns=OBJETIVO), tabla[OBJETIVO]


def cargar_train_colegio() -> tuple[pd.DataFrame, pd.Series]:
    """Carga X e y de entrenamiento con las variables del colegio (sin escalar)."""
    tabla = pd.read_csv(CARPETA_ENTRENAMIENTO / "train_colegio.csv", encoding="utf-8-sig")
    return tabla.drop(columns=OBJETIVO), tabla[OBJETIVO]


def particiones_cv(n_particiones: int = 5) -> KFold:
    """Validación cruzada reproducible: mismas particiones para todos los modelos."""
    return KFold(n_splits=n_particiones, shuffle=True, random_state=SEMILLA)


def validar_modelo(modelo, X: pd.DataFrame, y: pd.Series) -> dict[str, float]:
    """Validación cruzada de un modelo: promedio de R2, MAE y RMSE, y desviación del R2."""
    r = cross_validate(modelo, X, y, cv=particiones_cv(), scoring=METRICAS, n_jobs=-1)
    return {
        "R2": r["test_R2"].mean(),
        "R2_desv": r["test_R2"].std(),
        "MAE": -r["test_MAE"].mean(),
        "RMSE": -r["test_RMSE"].mean(),
        "segundos": r["fit_time"].mean(),
    }


def tabla_resultados(resultados: dict[str, dict[str, float]]) -> pd.DataFrame:
    """Tabla comparativa de modelos, de mejor a peor R2."""
    return pd.DataFrame(resultados).T.sort_values("R2", ascending=False)


def curva_regularizacion(modelo_clase, alphas, X: pd.DataFrame, y: pd.Series,
                         **parametros) -> pd.DataFrame:
    """Resultados de validación cruzada para cada valor de alpha (una fila por alpha)."""
    return pd.DataFrame({alpha: validar_modelo(modelo_clase(alpha=alpha, **parametros), X, y)
                         for alpha in alphas}).T


def predecir_cv(modelo, X: pd.DataFrame, y: pd.Series) -> pd.Series:
    """Predicción de cada fila de train hecha por un modelo que no la vio entrenando."""
    return pd.Series(cross_val_predict(modelo, X, y, cv=particiones_cv(), n_jobs=-1), index=y.index)


def referencias(X: pd.DataFrame, X_esc: pd.DataFrame, y: pd.Series) -> dict[str, dict[str, float]]:
    """Resultados de los modelos de referencia (con las mismas particiones) para comparar los nuevos."""
    gradient_boosting = GradientBoostingRegressor(random_state=SEMILLA)
    gradient_boosting_optuna = GradientBoostingRegressor(random_state=SEMILLA, **PARAMETROS_GB_OPTUNA)
    return {
        "Referencia (promedio)": validar_modelo(DummyRegressor(), X, y),
        "Regresión lineal": validar_modelo(LinearRegression(), X_esc, y),
        "Gradient Boosting": validar_modelo(gradient_boosting, X, y),
        "Gradient Boosting (Optuna)": validar_modelo(gradient_boosting_optuna, X, y),
    }


def buscar_con_optuna(crear_modelo: Callable, espacio: Callable[[optuna.Trial], dict],
                      X: pd.DataFrame, y: pd.Series, n_pruebas: int = 40) -> optuna.Study:
    """Busca con Optuna los hiperparámetros que maximizan el R2 en validación cruzada.

    ``espacio`` recibe una prueba de Optuna y devuelve los hiperparámetros a probar;
    ``crear_modelo`` construye el modelo con ellos.
    """
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    def objetivo(prueba: optuna.Trial) -> float:
        return validar_modelo(crear_modelo(**espacio(prueba)), X, y)["R2"]

    estudio = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=SEMILLA))
    estudio.optimize(objetivo, n_trials=n_pruebas)
    return estudio


def buscar_hiperparametros(X: pd.DataFrame, y: pd.Series, n_pruebas: int = 40) -> optuna.Study:
    """Busca con Optuna los hiperparámetros del Gradient Boosting."""
    def espacio(prueba: optuna.Trial) -> dict:
        return {
            "n_estimators": prueba.suggest_int("n_estimators", 100, 600, step=50),
            "learning_rate": prueba.suggest_float("learning_rate", 0.01, 0.2, log=True),
            "max_depth": prueba.suggest_int("max_depth", 2, 6),
            "subsample": prueba.suggest_float("subsample", 0.5, 1.0),
            "min_samples_leaf": prueba.suggest_int("min_samples_leaf", 5, 100, log=True),
            "max_features": prueba.suggest_float("max_features", 0.3, 1.0),
        }

    return buscar_con_optuna(lambda **p: GradientBoostingRegressor(random_state=SEMILLA, **p),
                             espacio, X, y, n_pruebas)


def error_por_nivel(y: pd.Series, residuo: pd.Series) -> pd.DataFrame:
    """Error promedio (real - predicho) según el nivel del puntaje real: bajo, medio o alto."""
    nivel = pd.qcut(y, 3, labels=["bajo", "medio", "alto"])
    resumen = residuo.groupby(nivel, observed=True).agg(["count", "mean"])
    return resumen.rename(columns={"count": "estudiantes", "mean": "error_promedio"}).round(1)


def metricas(y, prediccion) -> dict[str, float]:
    """R2, MAE y RMSE de unas predicciones."""
    return {"R2": r2_score(y, prediccion), "MAE": mean_absolute_error(y, prediccion),
            "RMSE": root_mean_squared_error(y, prediccion)}


def resumen_por_grupo(y: pd.Series, prediccion, grupo: pd.Series, minimo: int = 30) -> pd.DataFrame:
    """Métricas y error promedio (real - predicho) de cada grupo con al menos ``minimo`` estudiantes."""
    y = y.to_numpy()
    prediccion = np.asarray(prediccion)
    filas = {}
    for valor in sorted(grupo.unique()):
        marca = (grupo == valor).to_numpy()
        if marca.sum() < minimo:
            continue
        filas[valor] = {"estudiantes": int(marca.sum()), "puntaje_promedio": y[marca].mean(),
                        "error_promedio": (y[marca] - prediccion[marca]).mean(),
                        **metricas(y[marca], prediccion[marca])}
    return pd.DataFrame(filas).T.astype({"estudiantes": int})
