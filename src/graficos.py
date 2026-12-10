"""
graficos.py
===========
Estilo y funciones de gráficas compartidas por los cuadernillos del proyecto.
"""

import matplotlib.pyplot as plt

AZUL, NARANJA, GRIS = "#2a78d6", "#eb6834", "#8a8985"


def configurar_estilo() -> None:
    """Aplica el estilo visual del proyecto a todas las gráficas."""
    plt.rcParams.update({
        "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#c9c8c3", "axes.grid": True, "grid.color": "#e8e7e2",
        "grid.linewidth": 0.8, "axes.axisbelow": True,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.labelcolor": "#52514e",
        "xtick.color": "#52514e", "ytick.color": "#52514e", "figure.dpi": 100,
    })


def barras(ax, etiquetas, valores, titulo, colores=AZUL, horizontal=False,
           ylabel=None, rotar=0, anotar=False, decimales=2) -> None:
    """Gráfica de barras verticales u horizontales; ``anotar`` escribe cada valor."""
    etiquetas = [str(e) for e in etiquetas]
    if horizontal:
        ax.barh(etiquetas, valores, color=colores, height=0.6)
        ax.grid(axis="y", visible=False)
    else:
        ax.bar(etiquetas, valores, color=colores, width=0.7)
        ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", rotation=rotar)
    ax.set_title(titulo)
    if ylabel:
        ax.set_ylabel(ylabel)
    if anotar:
        margen = 0.02 * max(abs(v) for v in valores)
        for i, v in enumerate(valores):
            a_la_derecha = v > -margen
            ax.text(v + (0.01 if a_la_derecha else -0.01), i, f"{v:.{decimales}f}", va="center",
                    ha="left" if a_la_derecha else "right", fontsize=9, color="#52514e")


def histograma(ax, datos, titulo=None, color=AZUL, **kwargs) -> None:
    """Histograma con el estilo del proyecto (kwargs pasan a ``ax.hist``)."""
    ax.hist(datos, color=color, edgecolor="#fcfcfb", linewidth=0.8, **kwargs)
    if titulo:
        ax.set_title(titulo)
    ax.grid(axis="x", visible=False)


def curva_alpha(ax, alphas, valores, titulo, ylabel="R² (validación cruzada)") -> None:
    """Métrica según alpha (eje logarítmico), con el mejor valor resaltado."""
    ax.semilogx(alphas, valores, color=AZUL, linewidth=2, marker="o")
    mejor = valores.argmax()
    ax.scatter(alphas[mejor], valores[mejor], color=NARANJA, s=90, zorder=3)
    ax.set_title(titulo)
    ax.set_xlabel("alpha")
    ax.set_ylabel(ylabel)


def real_vs_predicho(ax, real, predicho, titulo) -> None:
    """Dispersión del valor real contra el predicho, con la diagonal de acierto perfecto."""
    ax.scatter(real, predicho, s=6, alpha=0.25, color=AZUL)
    limites = [min(real.min(), predicho.min()), max(real.max(), predicho.max())]
    ax.plot(limites, limites, color=NARANJA, linewidth=1.5)
    ax.set_title(titulo)
    ax.set_xlabel("Puntaje real")
    ax.set_ylabel("Puntaje predicho")


def historial_optuna(ax, estudio, referencia, etiqueta_referencia) -> None:
    """R² de cada prueba de Optuna, el mejor acumulado y una línea de referencia."""
    pruebas = estudio.trials_dataframe()
    ax.scatter(pruebas["number"], pruebas["value"], s=25, color=AZUL, alpha=0.7, label="Prueba")
    ax.plot(pruebas["number"], pruebas["value"].cummax(), color=NARANJA, linewidth=2,
            label="Mejor hasta el momento")
    ax.axhline(referencia, color=GRIS, linestyle="--", linewidth=1.5, label=etiqueta_referencia)
    ax.set_title("Búsqueda de Optuna")
    ax.set_xlabel("Prueba")
    ax.set_ylabel("R² (validación cruzada)")
    ax.legend()


def comparacion_r2(ax, comparacion, titulo="R² en validación cruzada (train)") -> None:
    """Barras horizontales del R² de cada modelo; la referencia del promedio va en naranja."""
    orden = comparacion.index[::-1]
    barras(ax, orden, comparacion["R2"].values[::-1], titulo,
           colores=[NARANJA if nombre == "Referencia (promedio)" else AZUL for nombre in orden],
           horizontal=True, anotar=True, decimales=3)


def curva_parametro(ax, valores, r2, titulo, xlabel, logaritmica=False) -> None:
    """R² según un hiperparámetro, con el mejor valor resaltado."""
    (ax.semilogx if logaritmica else ax.plot)(valores, r2, color=AZUL, linewidth=2, marker="o")
    mejor = list(r2).index(max(r2))
    ax.scatter(valores[mejor], r2[mejor], color=NARANJA, s=90, zorder=3)
    ax.set_title(titulo)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("R² (validación cruzada)")

