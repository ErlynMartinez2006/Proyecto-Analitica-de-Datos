"""
Interfaz del modelo final de Saber 11.

El usuario describe el colegio, al estudiante y su hogar, y recibe el puntaje global estimado,
qué grupos de variables lo suben o lo bajan y cómo cambiaría al variar una respuesta.

Uso local, desde la raíz del proyecto:  streamlit run despliegue/app.py
"""

from dataclasses import replace

import altair as alt
import pandas as pd
import streamlit as st

import estilos
from prediccion import (
    NO_SABE, Colegio, Estudiante, cargar_colegios, cargar_modelo, cargar_parametros,
    construir_fila, contribuciones,
)
from src.preparacion import ORDEN_EDUCACION
from src.variables import VARIABLES_RESUMEN_COLEGIO

BIENES = {"Automóvil": "TIENE_AUTOMOVIL", "Computador": "TIENE_COMPUTADOR",
          "Internet": "TIENE_INTERNET", "Lavadora": "TIENE_LAVADORA"}
PERSONAS = {"1 a 2": 1, "3 a 4": 2, "5 a 6": 3, "7 a 8": 4, "9 o más": 5}
ESTRATOS = ["1", "2", "3", "4", "5", "6", "Sin estrato"]
EDUCACION = [*ORDEN_EDUCACION, NO_SABE]
EDUCACION_CORTA = dict(zip(ORDEN_EDUCACION, [
    "Ninguno", "Primaria inc.", "Primaria", "Bachillerato inc.", "Bachillerato", "Técnica inc.",
    "Técnica", "Profesional inc.", "Profesional", "Postgrado"]))
JORNADAS = {"MAÑANA": "Mañana", "TARDE": "Tarde", "COMPLETA": "Completa", "UNICA": "Única",
            "NOCHE": "Noche", "SABATINA": "Sabatina"}
CARACTERES = {"ACADÉMICO": "Académico", "TÉCNICO": "Técnico",
              "TÉCNICO/ACADÉMICO": "Técnico/académico", "NO APLICA": "No aplica"}

st.set_page_config(page_title="Estimador Saber 11", page_icon=":material/school:",
                   layout="wide")
if "tema" not in st.session_state:
    st.session_state["tema"] = st.query_params.get("tema", estilos.TEMA)
tema = st.session_state["tema"] if st.session_state["tema"] in estilos.PALETAS else estilos.TEMA
colores = estilos.paleta(tema)


def cambiar_tema() -> None:
    nuevo = "oscuro" if st.session_state["tema"] == "claro" else "claro"
    st.session_state["tema"] = nuevo
    st.query_params["tema"] = nuevo


estilos.inyectar(tema)
with st.container(key="tema"):
    st.button(":material/dark_mode:" if tema == "claro" else ":material/light_mode:",
              key="boton_tema", on_click=cambiar_tema, type="tertiary",
              help="Cambiar a tema oscuro" if tema == "claro" else "Cambiar a tema claro")


@st.cache_resource
def modelo_final() -> dict:
    return cargar_modelo()


@st.cache_data
def datos() -> tuple[pd.DataFrame, dict]:
    return cargar_colegios(), cargar_parametros()


guardado = modelo_final()
modelo, columnas = guardado["modelo"], guardado["columnas"]
colegios, parametros = datos()
colegios = colegios.set_index("codigo_colegio")
metricas = parametros["metricas"]
promedio_region = parametros["puntaje"]["promedio"]
municipios_modelo = sorted(c.removeprefix("MCPIO_") for c in columnas
                           if c.startswith("MCPIO_") and c != "MCPIO_OTROS")

cabecera = st.container()

estilos.seccion("Describe el caso|, el modelo lo calcula.",
                "Elige el colegio, cuéntanos del estudiante y de su hogar. El modelo aprendió de los "
                f"resultados de {parametros['anios'][0]} a {parametros['anios'][1]} en Sogamoso y "
                "municipios cercanos, en Boyacá.", "caso")

# ---------------------------------------------------------------------------
# Formulario
# ---------------------------------------------------------------------------

if True:
    with st.container(key="hoja"):
        col_a, col_b, col_c = st.columns(3, gap="large")
        with col_a, st.container(key="grupo_colegio"):
            estilos.titulo_grupo("colegio", "Colegio", "Elige el colegio de la lista o descríbelo.")
            modo = st.segmented_control(
                "¿Cómo quieres indicar el colegio?", ["Buscar en la lista", "No está en la lista"],
                default="Buscar en la lista", required=True, key="modo_colegio")

            if modo == "Buscar en la lista":
                codigo = st.selectbox(
                    "Colegio", colegios.index, key="colegio", placeholder="Escribe el nombre",
                    index=colegios.index.get_loc(colegios["estudiantes"].idxmax()),
                    format_func=lambda c: f"{colegios.at[c, 'nombre'].title()} · "
                                          f"{colegios.at[c, 'municipio'].title()}",
                    help="Puedes escribir parte del nombre o del municipio para buscar.")
                datos_colegio = colegios.loc[codigo]
                jornadas = datos_colegio["jornadas"].split("|")
                jornada = st.segmented_control(
                    "Jornada", jornadas, default=jornadas[0], required=True, key="jornada_lista",
                    format_func=lambda j: JORNADAS.get(j, j.title()))
                naturaleza = "No oficial" if datos_colegio["naturaleza"] == "NO OFICIAL" else "Oficial"
                estilos.etiquetas([
                    (naturaleza, False), (datos_colegio["zona"].title(), False),
                    (CARACTERES.get(datos_colegio["caracter"], "Sin dato"), False),
                    (f"{int(datos_colegio['estudiantes'])} estudiantes en el entrenamiento", True)])
                colegio = Colegio(
                    municipio=datos_colegio["municipio"],
                    no_oficial=datos_colegio["naturaleza"] == "NO OFICIAL",
                    rural=datos_colegio["zona"] == "RURAL",
                    bilingue=datos_colegio["bilingue"] == "S",
                    sede_principal=datos_colegio["sede_principal"] == "S",
                    caracter=datos_colegio["caracter"], jornada=jornada,
                    promedios={v: float(datos_colegio[v]) for v in VARIABLES_RESUMEN_COLEGIO})
            else:
                estilos.nota("Sin el colegio de la lista, el modelo usa el promedio de todos los "
                             "colegios para el ambiente del colegio, así que la estimación es "
                             "menos precisa.")
                izquierda = derecha = st
                municipio = izquierda.selectbox(
                    "Municipio", [*municipios_modelo, "OTRO"], key="municipio",
                    format_func=lambda m: "Otro municipio" if m == "OTRO" else m.title())
                caracter = derecha.selectbox("Carácter", list(CARACTERES), key="caracter",
                                             format_func=CARACTERES.get)
                naturaleza = izquierda.segmented_control(
                    "Naturaleza", ["Oficial", "No oficial"], default="Oficial", required=True,
                    key="naturaleza")
                zona = derecha.segmented_control("Zona", ["Urbana", "Rural"], default="Urbana",
                                                 required=True, key="zona")
                jornada = izquierda.selectbox("Jornada", list(JORNADAS), key="jornada_manual",
                                              format_func=JORNADAS.get)
                bilingue = st.toggle("Colegio bilingüe", key="bilingue")
                colegio = Colegio(
                    municipio=municipio, no_oficial=naturaleza == "No oficial",
                    rural=zona == "Rural", bilingue=bilingue, sede_principal=True,
                    caracter=caracter, jornada=jornada,
                    promedios=parametros["promedio_global_colegio"])

        with col_b, st.container(key="grupo_estudiante"):
            estilos.titulo_grupo("estudiante", "Estudiante", "Género, edad y año del examen.")
            izquierda = derecha = st
            genero = izquierda.segmented_control("Género", ["Femenino", "Masculino"],
                                                 default="Femenino", required=True, key="genero")
            edad = derecha.number_input("Edad al presentar el examen", min_value=13, max_value=40,
                                        value=17, step=1, key="edad")
            anio = izquierda.slider(
                "Año del examen", *parametros["anios"], value=parametros["anios"][1], key="anio",
                help="El modelo solo conoce estos años. Para años posteriores, usa el último.")
            reside = st.toggle("Vive en el mismo municipio del colegio", value=True, key="reside")

        with col_c, st.container(key="grupo_hogar"):
            estilos.titulo_grupo("hogar", "Hogar", "Estrato, estudios de los padres y bienes.")
            estrato = st.segmented_control(
                "Estrato de la vivienda", ESTRATOS, default="2", required=True, key="estrato")
            izquierda = derecha = st
            educ_madre = izquierda.selectbox(
                "Educación de la madre", EDUCACION,
                index=EDUCACION.index("Secundaria (Bachillerato) completa"), key="educ_madre")
            educ_padre = derecha.selectbox(
                "Educación del padre", EDUCACION,
                index=EDUCACION.index("Secundaria (Bachillerato) completa"), key="educ_padre")
            personas = izquierda.selectbox("Personas en el hogar", list(PERSONAS), index=1,
                                           key="personas")
            cuartos = derecha.number_input("Cuartos para dormir", min_value=1, max_value=10,
                                           value=3, step=1, key="cuartos")
            bienes = st.pills("El hogar tiene", list(BIENES), selection_mode="multi",
                              default=["Computador", "Lavadora"], key="bienes",
                              help="Selecciona todos los que apliquen.")

estudiante = Estudiante(
    anio=anio, edad=int(edad), femenino=genero == "Femenino", reside_mismo_mcpio=reside,
    estrato=None if estrato == "Sin estrato" else int(estrato),
    educ_madre=educ_madre, educ_padre=educ_padre, cuartos=int(cuartos),
    personas=PERSONAS[personas], bienes=[BIENES[b] for b in bienes])

fila = construir_fila(colegio, estudiante, columnas, parametros["imputacion"])
estimado = float(modelo.predict(fila)[0])
base, aportes = contribuciones(modelo, fila)

# ---------------------------------------------------------------------------
# Resultado
# ---------------------------------------------------------------------------

puntaje = parametros["puntaje"]
distribucion = list(zip(puntaje["bordes"], puntaje["estudiantes"]))
total = sum(n for _, n in distribucion)
por_debajo = sum(n for desde, n in distribucion if desde + 10 <= estimado)
percentil = round(100 * por_debajo / total)
error = metricas["mae_test"]

with cabecera:
    estilos.barra_superior()
    if st.session_state.get("ultimo_puntaje") != round(estimado):
        st.session_state["ultimo_puntaje"] = round(estimado)
        st.session_state["pulso"] = "b" if st.session_state.get("pulso") == "a" else "a"
    estilos.flotante(estimado, st.session_state.get("pulso", "a"))
    estilos.hero(estimado, promedio_region, error, percentil, distribucion)

# ---------------------------------------------------------------------------
# Qué pesa en la estimación
# ---------------------------------------------------------------------------

estilos.seccion(
    "Qué pesa|en la estimación.",
    "El modelo parte del promedio y cada grupo de respuestas suma o resta puntos. "
    "Las barras verdes suben el puntaje y las rojas lo bajan.", "factores")

ordenados = aportes.sort_values(ascending=False)
estilos.ecuacion(base, float(aportes.sum()), estimado)
tabla, destacados = st.columns([7, 4], gap="large")
with tabla:
    estilos.barras_aportes(list(ordenados.items()))
with destacados:
    estilos.destacados((ordenados.index[0], float(ordenados.iloc[0])),
                       (ordenados.index[-1], float(ordenados.iloc[-1])))

# ---------------------------------------------------------------------------
# Escenarios: cómo cambia la estimación al variar una respuesta
# ---------------------------------------------------------------------------

estilos.seccion(
    "¿Qué pasaría|si cambiara una respuesta?",
    "Cambia una sola respuesta y deja las demás como están. El punto grande es la respuesta actual.",
    "escenarios")

ESCENARIOS = {
    "Estrato": ("estrato", [str(e) for e in range(1, 7)], lambda v: f"Estrato {v}"),
    "Educación de la madre": ("educ_madre", list(ORDEN_EDUCACION), EDUCACION_CORTA.get),
    "Educación del padre": ("educ_padre", list(ORDEN_EDUCACION), EDUCACION_CORTA.get),
    "Bienes del hogar": ("bienes", list(range(5)), lambda n: f"{n} de 4"),
    "Edad": ("edad", list(range(15, 23)), lambda e: f"{e} años"),
}

with st.container(key="escenarios"):
    variable = st.segmented_control("Variable que cambia", list(ESCENARIOS), default="Estrato",
                                    required=True, key="escenario")
    campo, valores, etiqueta = ESCENARIOS[variable]
    if campo == "bienes":
        estilos.nota("Los bienes se agregan en este orden: internet, computador, lavadora y automóvil.")

    orden_bienes = ["TIENE_INTERNET", "TIENE_COMPUTADOR", "TIENE_LAVADORA", "TIENE_AUTOMOVIL"]
    filas = []
    for valor in valores:
        cambios = {"bienes": orden_bienes[:valor]} if campo == "bienes" else {
            campo: int(valor) if campo in ("estrato", "edad") else valor}
        variante = replace(estudiante, **cambios)
        filas.append(construir_fila(colegio, variante, columnas, parametros["imputacion"]))
    valores_actuales = {"estrato": estrato, "educ_madre": educ_madre, "educ_padre": educ_padre,
                        "bienes": len(bienes), "edad": int(edad)}
    escenarios = pd.DataFrame({
        "opcion": [etiqueta(v) for v in valores],
        "puntaje": modelo.predict(pd.concat(filas, ignore_index=True)),
        "actual": [v == valores_actuales[campo] for v in valores],
    })
    escenarios["tipo"] = escenarios["actual"].map({True: "Respuesta actual", False: "Otra opción"})

    # Puntos unidos por una línea: el eje no empieza en 0, así que barras exagerarían las diferencias
    base_escenarios = alt.Chart(escenarios).encode(
        x=alt.X("opcion:N", sort=None, title=None,
                axis=alt.Axis(labelAngle=0, labelLimit=180, labelOverlap=False, grid=False)),
        y=alt.Y("puntaje:Q", title="Puntaje estimado",
                scale=alt.Scale(domain=[escenarios["puntaje"].min() - 12,
                                        escenarios["puntaje"].max() + 14], nice=False)),
        tooltip=[alt.Tooltip("opcion:N", title=variable),
                 alt.Tooltip("puntaje:Q", title="Puntaje", format=".0f")])
    grafica = base_escenarios.mark_line(color=colores.APAGADO, strokeWidth=2.5) + base_escenarios.mark_circle(
        opacity=1).encode(
        color=alt.Color("tipo:N", scale=alt.Scale(domain=["Respuesta actual", "Otra opción"],
                                                  range=[colores.LAGUNA, colores.APAGADO]),
                        legend=None),
        size=alt.condition("datum.actual", alt.value(340), alt.value(110)))
    textos = base_escenarios.mark_text(dy=-18, fontSize=13, fontWeight=600, color=colores.TINTA).encode(
        text=alt.Text("puntaje:Q", format=".0f"))
    minimo, maximo = escenarios.loc[escenarios["puntaje"].idxmin()], escenarios.loc[
        escenarios["puntaje"].idxmax()]
    st.altair_chart(
        (grafica + textos).properties(height=300).configure(**estilos.config_altair(colores)), theme=None,
        alt=f"Puntaje estimado según {variable.lower()}: va de {minimo['puntaje']:.0f} "
            f"({minimo['opcion']}) a {maximo['puntaje']:.0f} ({maximo['opcion']}).")
    estilos.lectura_escenario(
        f"Según {variable.lower()}, la estimación va de <b>{minimo['puntaje']:.0f}</b> "
        f"({minimo['opcion']}) a <b>{maximo['puntaje']:.0f}</b> ({maximo['opcion']}). "
        "Son asociaciones aprendidas de los datos, no efectos causales.")

# ---------------------------------------------------------------------------
# Sobre el modelo
# ---------------------------------------------------------------------------

estilos.seccion(
    "Sobre el modelo|y sus límites.",
    "LightGBM con variables del colegio, elegido tras comparar varios modelos con validación "
    "cruzada. Usa las respuestas del estudiante y de su hogar, las características del colegio y "
    "el ambiente del colegio (promedios de educación de los padres, estrato, internet, "
    "computador, edad y proporción de mujeres). No usa los puntajes por área.", "modelo")
estilos.cifras_modelo(metricas["r2_test"], metricas["mae_test"], metricas["r2_temporal"])
estilos.limites([
    "El modelo explica cerca del 38 % de la variación del puntaje. El resto depende de cosas que "
    "los datos no recogen, como el esfuerzo, la preparación o el día del examen.",
    "Tiende a sobreestimar los puntajes bajos y a subestimar los altos (unos 30 puntos), así que "
    "las estimaciones se concentran cerca del promedio.",
    "Con años posteriores a 2022 el desempeño baja, así que conviene tomarlo como una referencia.",
    "Sirve para entender tendencias de grupo, no para juzgar a un estudiante en particular.",
])
estilos.pie("Proyecto de Analítica de datos con resultados del examen Saber 11 del ICFES.")
