
import pandas as pd
from sklearn.model_selection import KFold, cross_validate, cross_val_predict

from .preparacion import CARPETA_ENTRENAMIENTO, OBJETIVO

SEMILLA = 42
METRICAS = {"R2": "r2", "MAE": "neg_mean_absolute_error", "RMSE": "neg_root_mean_squared_error"}


def cargar_train(escalado: bool = False) -> tuple[pd.DataFrame, pd.Series]:
    """Carga X e y de entrenamiento (con o sin escalar)."""
    archivo = "train_escalado.csv" if escalado else "train.csv"
    tabla = pd.read_csv(CARPETA_ENTRENAMIENTO / archivo, encoding="utf-8-sig")
    return tabla.drop(columns=OBJETIVO), tabla[OBJETIVO]


def particiones_cv(n_particiones: int = 5) -> KFold:
    """Validación cruzada reproducible: mismas particiones para todos los modelos."""
    return KFold(n_splits=n_particiones, shuffle=True, random_state=SEMILLA)


def validar_modelo(modelo, X: pd.DataFrame, y: pd.Series) -> dict[str, float]:
    """Promedio en validación cruzada de R2, MAE y RMSE, más la desviación del R2."""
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
