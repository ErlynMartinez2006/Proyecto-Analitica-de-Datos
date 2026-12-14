"""
preparar_datos.py
=================
Genera los dos archivos que necesita la interfaz (``despliegue/datos/``):

* ``colegios.csv``: un colegio por fila, con su nombre, sus características (las que el
  modelo usa: municipio, naturaleza, carácter, zona, jornadas...) y los promedios del
  colegio calculados con train (``resumen_colegios.csv`` de cuadernillos/03).
* ``parametros.json``: valores de relleno de train, promedios globales (para colegios que no
  están en la lista), distribución del puntaje en train y métricas del modelo.

Se ejecuta una vez, desde la raíz del proyecto, después de los cuadernillos 02 y 03:

    python despliegue/preparar_datos.py

Los archivos generados son pequeños y se suben al repositorio, así el despliegue no
necesita ``data/entrenamiento/`` ni ``data/modificado/`` (que están en .gitignore).
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.modelado import cargar_train  # noqa: E402
from src.preparacion import (  # noqa: E402
    CARPETA_MODIFICADO, OBJETIVO, cargar_datos, crear_variables,
    eliminar_duplicados, filtrar_objetivo_valido, filtrar_registros_validos,
)
from src.variables import COLUMNA_COLEGIO, VARIABLES_RESUMEN_COLEGIO  # noqa: E402

CARPETA_SALIDA = Path(__file__).resolve().parent / "datos"

# Métricas de modelamientos/README.md (cuadernillo 08)
METRICAS = {"r2_test": 0.378, "mae_test": 28.36, "rmse_test": 35.23,
            "r2_temporal": 0.301, "mae_temporal": 31.18}

# Columnas con nulos en train (cuadernillo 02, ``ajustar_imputacion``)
COLUMNAS_IMPUTADAS = ["COLE_BILINGUE", "EDAD", "RESIDE_MISMO_MCPIO", "ESTRATO", "EDUC_MADRE",
                      "EDUC_PADRE", "CUARTOS_HOGAR", "PERSONAS_HOGAR", "ESTU_FEMENINO",
                      "TIENE_AUTOMOVIL", "TIENE_COMPUTADOR", "TIENE_INTERNET", "TIENE_LAVADORA"]

CARACTERISTICAS = {
    "nombre": "COLE_NOMBRE_ESTABLECIMIENTO", "municipio": "COLE_MCPIO_UBICACION",
    "naturaleza": "COLE_NATURALEZA", "caracter": "COLE_CARACTER", "zona": "COLE_AREA_UBICACION",
    "bilingue": "COLE_BILINGUE", "sede_principal": "COLE_SEDE_PRINCIPAL",
}


def moda(serie: pd.Series):
    """Valor más frecuente (nulo si la serie no tiene datos)."""
    serie = serie.dropna()
    return serie.mode().iloc[0] if len(serie) else np.nan


def catalogo_colegios(df: pd.DataFrame, resumen: pd.DataFrame) -> pd.DataFrame:
    """Características de cada colegio de ``resumen`` (los que aparecen en train)."""
    df = df[df[COLUMNA_COLEGIO].isin(resumen["codigo_colegio"])]
    grupos = df.groupby(COLUMNA_COLEGIO)
    catalogo = pd.DataFrame({nueva: grupos[original].agg(moda)
                             for nueva, original in CARACTERISTICAS.items()})
    # jornadas del colegio, de la más a la menos frecuente
    catalogo["jornadas"] = grupos["COLE_JORNADA"].agg(lambda s: "|".join(s.value_counts().index))
    catalogo["puntaje_promedio"] = grupos[OBJETIVO].mean().round(1)
    catalogo["caracter"] = catalogo["caracter"].fillna("SIN_DATO")
    catalogo.index.name = "codigo_colegio"

    promedios = resumen.set_index("codigo_colegio")
    catalogo = catalogo.join(promedios)
    return catalogo.reset_index().sort_values(["municipio", "nombre"])


def main() -> None:
    df = filtrar_objetivo_valido(filtrar_registros_validos(eliminar_duplicados(cargar_datos())))
    df = crear_variables(df)
    resumen = pd.read_csv(CARPETA_MODIFICADO / "resumen_colegios.csv", encoding="utf-8-sig")
    catalogo = catalogo_colegios(df, resumen)

    X, y = cargar_train()
    conteo, bordes = np.histogram(y, bins=np.arange(0, 501, 10))
    parametros = {
        # train.csv ya está imputado; la moda y la mediana no cambian al rellenar con ellas,
        # así que se recalculan con la misma regla de ajustar_imputacion
        "imputacion": {c: float(X[c].mode().iloc[0] if X[c].nunique() <= 2 else X[c].median())
                       for c in COLUMNAS_IMPUTADAS},
        "promedio_global_colegio": X[VARIABLES_RESUMEN_COLEGIO].mean().round(4).to_dict(),
        "puntaje": {"promedio": round(float(y.mean()), 1), "mediana": float(y.median()),
                    "bordes": bordes[:-1].tolist(), "estudiantes": conteo.tolist()},
        "anios": [int(X["ANIO"].min()), int(X["ANIO"].max())],
        "metricas": METRICAS,
    }

    CARPETA_SALIDA.mkdir(exist_ok=True)
    catalogo.to_csv(CARPETA_SALIDA / "colegios.csv", index=False, encoding="utf-8")
    (CARPETA_SALIDA / "parametros.json").write_text(
        json.dumps(parametros, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"colegios.csv: {len(catalogo)} colegios | parametros.json guardado en {CARPETA_SALIDA}")


if __name__ == "__main__":
    main()
