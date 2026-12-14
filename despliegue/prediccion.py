"""
prediccion.py
=============
Convierte las respuestas del formulario en la fila de variables que espera el modelo final
(``modelamientos/modelo_final.joblib``), con las mismas codificaciones de ``src/preparacion.py``
y los promedios del colegio de ``src/variables.py``.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src.preparacion import ORDEN_EDUCACION  # noqa: E402
from src.variables import BIENES_HOGAR, VARIABLES_RESUMEN_COLEGIO  # noqa: E402

RUTA_MODELO = RAIZ / "modelamientos" / "modelo_final.joblib"
CARPETA_DATOS = Path(__file__).resolve().parent / "datos"

NO_SABE = "No sabe"

# Grupos de variables para explicar la estimación (contribuciones de LightGBM)
GRUPOS = {
    "Ambiente del colegio": [f"COLE_{v}_PROM" for v in VARIABLES_RESUMEN_COLEGIO],
    "Tipo de colegio": ["COLE_BILINGUE", "COLE_SEDE_PRINCIPAL", "COLE_NO_OFICIAL", "COLE_RURAL"],
    "Jornada y carácter": ["JORNADA_", "CARACTER_"],
    "Municipio": ["MCPIO_", "RESIDE_MISMO_MCPIO"],
    "Educación de los padres": ["EDUC_MADRE", "EDUC_PADRE", "EDUC_MADRE_NO_SABE",
                                "EDUC_PADRE_NO_SABE"],
    "Bienes del hogar": BIENES_HOGAR,
    "Estrato y vivienda": ["ESTRATO", "CUARTOS_HOGAR", "PERSONAS_HOGAR"],
    "Estudiante": ["EDAD", "ESTU_FEMENINO"],
    "Año del examen": ["ANIO"],
}


@dataclass
class Colegio:
    """Características del colegio que usa el modelo."""
    municipio: str
    no_oficial: bool
    rural: bool
    bilingue: bool
    sede_principal: bool
    caracter: str
    jornada: str
    promedios: dict[str, float]


@dataclass
class Estudiante:
    """Respuestas del estudiante y de su hogar."""
    anio: int
    edad: int
    femenino: bool
    reside_mismo_mcpio: bool
    estrato: int | None          # None = sin estrato (se imputa como en train)
    educ_madre: str
    educ_padre: str
    cuartos: int
    personas: int                # rango 1 a 5, igual que PERSONAS_HOGAR
    bienes: list[str]            # nombres de BIENES_HOGAR que tiene el hogar


def cargar_modelo() -> dict:
    """Diccionario guardado en el cuadernillo 07: modelo, columnas y variables del colegio."""
    return joblib.load(RUTA_MODELO)


def cargar_colegios() -> pd.DataFrame:
    return pd.read_csv(CARPETA_DATOS / "colegios.csv", dtype={"codigo_colegio": str})


def cargar_parametros() -> dict:
    return json.loads((CARPETA_DATOS / "parametros.json").read_text(encoding="utf-8"))


def _educacion(respuesta: str, mediana: float) -> tuple[float, int]:
    """Nivel ordinal y el indicador ``*_NO_SABE`` (si no sabe, nivel = mediana de train)."""
    if respuesta == NO_SABE:
        return mediana, 1
    return float(ORDEN_EDUCACION[respuesta]), 0


def construir_fila(colegio: Colegio, estudiante: Estudiante, columnas: list[str],
                   imputacion: dict[str, float]) -> pd.DataFrame:
    """Una fila con las columnas del modelo, en su orden; las one-hot que no aplican quedan en 0."""
    fila = dict.fromkeys(columnas, 0.0)
    educ_madre, madre_no_sabe = _educacion(estudiante.educ_madre, imputacion["EDUC_MADRE"])
    educ_padre, padre_no_sabe = _educacion(estudiante.educ_padre, imputacion["EDUC_PADRE"])
    fila.update({
        "COLE_BILINGUE": int(colegio.bilingue), "COLE_SEDE_PRINCIPAL": int(colegio.sede_principal),
        "COLE_NO_OFICIAL": int(colegio.no_oficial), "COLE_RURAL": int(colegio.rural),
        "ANIO": estudiante.anio, "EDAD": estudiante.edad,
        "ESTU_FEMENINO": int(estudiante.femenino),
        "RESIDE_MISMO_MCPIO": int(estudiante.reside_mismo_mcpio),
        "ESTRATO": imputacion["ESTRATO"] if estudiante.estrato is None else estudiante.estrato,
        "EDUC_MADRE": educ_madre, "EDUC_PADRE": educ_padre,
        "EDUC_MADRE_NO_SABE": madre_no_sabe, "EDUC_PADRE_NO_SABE": padre_no_sabe,
        "CUARTOS_HOGAR": estudiante.cuartos, "PERSONAS_HOGAR": estudiante.personas,
        **{bien: int(bien in estudiante.bienes) for bien in BIENES_HOGAR},
        **{f"COLE_{v}_PROM": colegio.promedios[v] for v in VARIABLES_RESUMEN_COLEGIO},
    })
    # Municipios con pocos estudiantes se agruparon en OTROS al entrenar
    municipio = f"MCPIO_{colegio.municipio}"
    fila[municipio if municipio in fila else "MCPIO_OTROS"] = 1
    for prefijo, valor in (("CARACTER", colegio.caracter), ("JORNADA", colegio.jornada)):
        columna = f"{prefijo}_{valor}"
        if columna in fila:
            fila[columna] = 1
    return pd.DataFrame([fila], columns=columnas)


def contribuciones(modelo, fila: pd.DataFrame) -> tuple[float, pd.Series]:
    """Punto de partida del modelo y aporte de cada grupo de variables (en puntos).

    LightGBM reparte la estimación entre las variables (valores SHAP exactos para árboles):
    estimación = punto de partida + suma de aportes.
    """
    valores = pd.Series(modelo.predict(fila, pred_contrib=True)[0], index=[*fila.columns, "base"])
    aportes = {}
    for grupo, patrones in GRUPOS.items():
        columnas = [c for c in fila.columns if any(c == p or (p.endswith("_") and c.startswith(p))
                                                    for p in patrones)]
        aportes[grupo] = valores[columnas].sum()
    return float(valores["base"]), pd.Series(aportes)
