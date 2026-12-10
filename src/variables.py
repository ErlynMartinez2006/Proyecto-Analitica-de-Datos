"""
variables.py
============
Funciones para crear variables nuevas a partir de los datos ya preparados.

Hay dos grupos de variables:

* Índices del hogar (``crear_indices_hogar``): combinan variables de cada estudiante.
  No necesitan ajustarse con train.
* Resumen del colegio (``ajustar_resumen_colegio`` y ``aplicar_resumen_colegio``): promedios
  de las características de los estudiantes de cada colegio. Se calculan SOLO con train y se
  aplican a train y a test, así el test no influye en ninguna variable. Ninguna usa el puntaje.

El código del colegio se elimina en la preparación; ``cargar_codigos_colegio`` lo recupera
del CSV original, en el mismo orden de las filas de train y de test.
"""

from __future__ import annotations

import pandas as pd

from .preparacion import (
    OBJETIVO, cargar_datos, dividir_train_test, eliminar_duplicados, filtrar_objetivo_valido,
    filtrar_registros_validos,
)

COLUMNA_COLEGIO = "COLE_COD_DANE_ESTABLECIMIENTO"
BIENES_HOGAR = ["TIENE_AUTOMOVIL", "TIENE_COMPUTADOR", "TIENE_INTERNET", "TIENE_LAVADORA"]
VARIABLES_RESUMEN_COLEGIO = ["EDUC_MADRE", "EDUC_PADRE", "ESTRATO", "TIENE_INTERNET",
                             "TIENE_COMPUTADOR", "EDAD", "ESTU_FEMENINO"]
PESO_PROMEDIO_GLOBAL = 10  # estudiantes "virtuales" con el promedio global (suaviza colegios pequeños)


# ---------------------------------------------------------------------------
# 1. Código del colegio
# ---------------------------------------------------------------------------

def cargar_codigos_colegio(columna: str = COLUMNA_COLEGIO) -> tuple[pd.Series, pd.Series]:
    """Código del colegio de cada estudiante de train y de test, en el orden de ``train.csv`` y ``test.csv``.

    Repite del cuadernillo de preparación solo los pasos que cambian las filas (duplicados,
    registros válidos, objetivo válido y partición con la misma semilla).
    """
    df = filtrar_registros_validos(eliminar_duplicados(cargar_datos()))
    df = filtrar_objetivo_valido(df[[OBJETIVO, columna]])
    codigos_train, codigos_test, _, _ = dividir_train_test(df[columna], df[OBJETIVO])
    return codigos_train.reset_index(drop=True), codigos_test.reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2. Índices del hogar (por estudiante)
# ---------------------------------------------------------------------------

def crear_indices_hogar(X: pd.DataFrame) -> pd.DataFrame:
    """Agrega variables que combinan las del hogar de cada estudiante.

    * ``BIENES_HOGAR``: cuántos de automóvil, computador, internet y lavadora tiene (0 a 4).
    * ``EDUC_PADRES_PROM`` y ``EDUC_PADRES_MAX``: promedio y máximo de la educación del padre y la madre.
    * ``PERSONAS_POR_CUARTO``: personas del hogar entre cuartos (hacinamiento).
    """
    X = X.copy()
    X["BIENES_HOGAR"] = X[BIENES_HOGAR].sum(axis=1)
    X["EDUC_PADRES_PROM"] = X[["EDUC_MADRE", "EDUC_PADRE"]].mean(axis=1)
    X["EDUC_PADRES_MAX"] = X[["EDUC_MADRE", "EDUC_PADRE"]].max(axis=1)
    X["PERSONAS_POR_CUARTO"] = X["PERSONAS_HOGAR"] / X["CUARTOS_HOGAR"]
    return X


# ---------------------------------------------------------------------------
# 3. Resumen del colegio (se ajusta con train)
# ---------------------------------------------------------------------------

def ajustar_resumen_colegio(X_train: pd.DataFrame, codigos_train: pd.Series,
                            variables: list[str] = VARIABLES_RESUMEN_COLEGIO,
                            peso_global: int = PESO_PROMEDIO_GLOBAL) -> dict:
    """Promedio suavizado de cada variable por colegio, calculado con train.

    El promedio de un colegio se acerca al promedio global cuando tiene pocos estudiantes:
    ``(n * promedio_colegio + peso_global * promedio_global) / (n + peso_global)``.
    Devuelve los promedios globales, el de cada colegio y cuántos estudiantes tiene.
    """
    codigos = codigos_train.set_axis(X_train.index)
    global_ = X_train[variables].mean()
    suma = X_train[variables].groupby(codigos).sum()
    n = codigos.value_counts()
    suavizado = (suma + peso_global * global_) / (n.loc[suma.index].values[:, None] + peso_global)
    return {"global": global_, "promedios": suavizado, "estudiantes": n}


def aplicar_resumen_colegio(X: pd.DataFrame, codigos: pd.Series, resumen: dict) -> pd.DataFrame:
    """Agrega ``COLE_<variable>_PROM`` a X.

    Un colegio que no aparece en train recibe el promedio global.
    """
    X = X.copy()
    codigos = codigos.set_axis(X.index)
    promedios = resumen["promedios"].reindex(codigos.values).set_axis(X.index)
    promedios = promedios.fillna(resumen["global"])
    for variable in promedios.columns:
        X[f"COLE_{variable}_PROM"] = promedios[variable]
    return X
