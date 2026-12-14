"""
estilos.py
==========
Apariencia de la interfaz (``app.py``): tema oscuro al estilo de las páginas de producto de Apple
y los bloques HTML que Streamlit no trae (barra de navegación, escena central con el puntaje,
barras de aportes, cifras del modelo).

Paleta:
    fondo     #131313   página
    superficie #1C1C1E  tarjetas
    línea     #2B2B2B   bordes
    gris      #86868B   texto secundario
    azul      #1561F0   color de acento (la estimación)
"""

from __future__ import annotations

from types import SimpleNamespace

import streamlit as st

# Tema con el que arranca la página ("claro" u "oscuro"). El botón de la barra permite cambiarlo.
TEMA = "claro"

PALETAS = {
    "claro": dict(LAGUNA="#1561F0", TINTA="#1D1D1F", SUAVE="#6E6E73", LINEA="#E5E5EA",
                  REJILLA="#EDEDF0", APAGADO="#C7C7CC"),
    "oscuro": dict(LAGUNA="#3B82F7", TINTA="#F5F5F7", SUAVE="#86868B", LINEA="#2B2B2B",
                   REJILLA="#262628", APAGADO="#48484A"),
}


def paleta(tema: str) -> SimpleNamespace:
    return SimpleNamespace(**PALETAS[tema])


MENOS = "−"


def numero(valor: float, cifras: int = 0, signo: bool = False) -> str:
    """Número con coma decimal y signo menos tipográfico."""
    texto = f"{abs(valor):.{cifras}f}".replace(".", ",")
    if valor < 0 and float(texto.replace(",", ".")) != 0:
        return MENOS + texto
    return ("+" if signo else "") + texto


def config_altair(p: SimpleNamespace) -> dict:
    """Estilo de las gráficas Altair según la paleta del tema activo."""
    return dict(
        background="rgba(0,0,0,0)", font="Inter, sans-serif", view={"stroke": None},
        axis={"domain": False, "tickColor": p.LINEA, "gridColor": p.REJILLA, "labelColor": p.SUAVE,
              "titleColor": p.SUAVE, "labelFontSize": 12, "titleFontSize": 12,
              "titleFontWeight": 500, "labelPadding": 6},
        legend={"labelColor": p.SUAVE, "labelFontSize": 12})


CSS = """
<style>
:root {
  --azul: #1561F0; --azul-claro: #5B9BFF; --sube: #30D158; --baja: #FF5C6C;
  --fondo: #131313; --papel: #1C1C1E; --tinta: #F5F5F7; --suave: #86868B; --linea: #2B2B2B;
  --titulo: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
}

.stApp { background: var(--fondo); }
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
footer, #MainMenu { display: none !important; }
.block-container { max-width: 1180px; padding: 5.2rem 2rem 4rem; }
[data-testid="stVerticalBlock"] { gap: 1rem; }
.stElementContainer:has(> style) { display: none; }
.stApp [data-stale="true"] { opacity: 1 !important; transition: none !important; }
[data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2 { padding: 0; }

/* Barra de navegación */
.nav { position: fixed; top: 0; left: 0; right: 0; z-index: 999; height: 52px;
  background: rgba(19,19,19,.78); backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px); border-bottom: 1px solid var(--linea); }
.nav-interior { max-width: 1180px; margin: 0 auto; padding: 0 2rem; height: 100%;
  display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 1rem; }
.nav .marca { display: flex; align-items: center; gap: .55rem; font-weight: 600; font-size: .95rem;
  color: var(--tinta); letter-spacing: -.01em; }
.nav .marca svg { width: 22px; height: 22px; }
.nav .enlaces { display: flex; gap: .15rem; }
.nav .enlaces a { color: #C7C7CC; font-size: .9rem; padding: .38rem .8rem; border-radius: 999px;
  text-decoration: none; transition: background .2s, color .2s; }
.nav .enlaces a:hover { color: #fff; background: #232325; }
.nav .enlaces a:first-child { background: #2B2B2B; color: #fff; }
.nav .vivo { justify-self: end; display: inline-flex; align-items: center; gap: .6rem; white-space: nowrap;
  padding: .28rem .35rem .28rem .9rem; border-radius: 999px; background: rgba(21,97,240,.16);
  border: 1px solid rgba(91,155,255,.45); box-shadow: 0 0 22px -4px rgba(21,97,240,.7);
  font-size: .82rem; font-weight: 500; color: #BBD4FF; }
.nav .vivo::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: #5B9BFF;
  box-shadow: 0 0 8px #5B9BFF; animation: latido 2.4s ease-in-out infinite; }
@keyframes latido { 50% { opacity: .35; } }
.nav .vivo b { order: 3; background: #1561F0; color: #fff; font-size: 1.05rem; font-weight: 700;
  padding: .12rem .75rem; border-radius: 999px; font-variant-numeric: tabular-nums; letter-spacing: -.01em; }
.nav .vivo i { order: 2; font-style: normal; }

/* Escena central */
.hero { text-align: center; padding: 2.2rem 0 1rem; }
.hero h1 { font-family: var(--titulo); font-weight: 700; letter-spacing: -.045em; line-height: 1.02;
  font-size: clamp(2.9rem, 8.4vw, 6.6rem); margin: 0; padding: 0; color: #fff; }
.hero h1 .tenue { color: #86868B; }
.cifra { --num: var(--meta); counter-reset: n var(--num); animation: contar 1.1s cubic-bezier(.2,.7,.2,1) both;
  font-variant-numeric: tabular-nums; }
.cifra::before { content: counter(n); }
@property --num { syntax: "<integer>"; inherits: false; initial-value: 0; }
@keyframes contar { from { --num: 0; } }
.hero .bajada { font-size: clamp(1.05rem, 1.6vw, 1.35rem); line-height: 1.45; color: var(--suave);
  max-width: 40rem; margin: 1.3rem auto 0; }
.escena { position: relative; margin: 1.2rem auto 0; max-width: 1020px; }
.escena::before { content: ""; position: absolute; inset: -6% -8% -12%; pointer-events: none;
  background: radial-gradient(50% 50% at 50% 66%, rgba(21,97,240,.30), rgba(21,97,240,.07) 50%, transparent 72%); animation: aparece 1.4s ease-out .2s both; }
.escena svg { position: relative; width: 100%; height: auto; display: block; overflow: visible; }
.escena text { font-family: var(--titulo); }
.escena .eje { font-size: 12.5px; fill: #7A7A80; }
.escena .etiqueta-prom { font-size: 12.5px; fill: #A1A1A6; }
.escena .etiqueta-est { font-size: 15px; font-weight: 600; fill: #fff; }
.escena .etiqueta-rango { font-size: 12.5px; fill: #9DBBFF; }
.trazo { stroke-dasharray: 1; stroke-dashoffset: 1; animation: trazar 1.7s cubic-bezier(.4,0,.2,1) .1s forwards; }
@keyframes trazar { to { stroke-dashoffset: 0; } }
.relleno { animation: aparece 1.2s ease-out .9s both; }
@keyframes aparece { from { opacity: 0; } }
.banda { animation: aparece 1s ease-out 1.5s both; }
.esfera { animation: cae .9s cubic-bezier(.3,1.5,.5,1) 1.3s both; transform-box: fill-box; }
@keyframes cae { from { transform: translateY(-70px); opacity: 0; } }
.flota { animation: flota 4.2s ease-in-out 2.4s infinite; transform-box: fill-box; }
@keyframes flota { 50% { transform: translateY(-5px); } }
.aureola { transform-origin: center; transform-box: fill-box; animation: pulso 2.8s ease-out 2.2s infinite; }
@keyframes pulso { from { transform: scale(.8); opacity: .55; } to { transform: scale(2.6); opacity: 0; } }
.guia { animation: aparece .8s ease-out 1.6s both; }

.datos { display: grid; grid-template-columns: repeat(3, 1fr); max-width: 880px; margin: 1.8rem auto 0; }
.datos > div { padding: .3rem 1.2rem; }
.datos > div + div { border-left: 1px solid var(--linea); }
.datos b { display: block; font-family: var(--titulo); font-weight: 700; font-size: clamp(1.7rem, 3vw, 2.4rem);
  letter-spacing: -.03em; color: #fff; font-variant-numeric: tabular-nums; }
.datos b.sube { color: var(--sube); } .datos b.baja { color: var(--baja); }
.datos span { display: block; font-size: .92rem; color: var(--suave); line-height: 1.4; margin-top: .2rem; }
.aviso { margin: 1.6rem 0 0 !important; font-size: .85rem !important; color: #636366; text-align: center; }

/* Secciones */
.seccion { text-align: center; padding: 5.2rem 0 1.6rem; scroll-margin-top: 4rem; }
.seccion h2 { font-family: var(--titulo); font-weight: 700; letter-spacing: -.04em; line-height: 1.05;
  font-size: clamp(2rem, 4.6vw, 3.5rem); margin: 0 auto; color: #fff; max-width: 46rem; }
.seccion h2 .tenue { color: #86868B; }
.seccion p { color: var(--suave); font-size: clamp(1.02rem, 1.4vw, 1.2rem); line-height: 1.5;
  margin: 1rem auto 0; max-width: 40rem; }

/* Formulario */
.st-key-hoja { background: var(--papel); border: 1px solid var(--linea); border-radius: 28px;
  padding: 1.6rem 1.8rem 1.8rem; }
[class*="st-key-grupo_"] { gap: .9rem; }
div[data-testid="stColumn"]:not(:first-child) > div > [class*="st-key-grupo_"],
div[data-testid="stColumn"]:not(:first-child) [class*="st-key-grupo_"] { }
.grupo-titulo { display: flex; align-items: center; gap: .9rem; margin-bottom: .9rem; }
.grupo-titulo .icono { flex: none; width: 42px; height: 42px; border-radius: 13px; background: rgba(21,97,240,.16);
  color: var(--azul-claro); display: grid; place-items: center; }
.grupo-titulo svg { width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 1.8;
  stroke-linecap: round; stroke-linejoin: round; }
.grupo-titulo h3 { font-family: var(--titulo); font-size: 1.25rem; font-weight: 650; letter-spacing: -.02em;
  margin: 0; padding: 0; line-height: 1.15; color: #fff; }
.grupo-titulo p { margin: .15rem 0 0; color: var(--suave); font-size: .9rem; line-height: 1.35; }
.etiquetas { display: flex; flex-wrap: wrap; gap: .4rem; margin: .2rem 0 .4rem; }
.etiqueta { font-size: .8rem; font-weight: 500; padding: .26rem .68rem; border-radius: 999px;
  background: rgba(21,97,240,.18); color: #8DB6FF; }
.etiqueta.tenue { background: #2B2B2B; color: var(--suave); }
.nota { color: var(--suave); font-size: .9rem; line-height: 1.45; margin: 0 0 .5rem !important; }
.st-key-hoja label p, .st-key-escenarios label p { font-weight: 500; font-size: .9rem; color: #C7C7CC; }
.st-key-hoja [data-baseweb="select"] > div, .st-key-hoja [data-baseweb="input"] { background: #262628; }
:focus-visible { outline: 2px solid var(--azul-claro); outline-offset: 2px; }

/* Ecuación de la estimación */
.ecuacion { display: flex; flex-wrap: wrap; justify-content: center; align-items: flex-end; gap: 1.1rem 2.2rem;
  margin: 1rem 0 1.4rem; }
.ecuacion .termino { display: grid; gap: .2rem; text-align: center; }
.ecuacion .valor { font-family: var(--titulo); font-weight: 700; font-size: clamp(2.4rem, 5vw, 3.6rem);
  letter-spacing: -.045em; line-height: 1; color: #fff; font-variant-numeric: tabular-nums; }
.ecuacion .valor.sube { color: var(--sube); } .ecuacion .valor.baja { color: var(--baja); }
.ecuacion .nombre { font-size: .9rem; color: var(--suave); }
.ecuacion .signo { font-family: var(--titulo); font-size: 2rem; color: #48484A; padding-bottom: 1.4rem; line-height: 1; }

/* Barras de aportes */
.aportes { display: grid; gap: .1rem; margin-top: .4rem; }
.aporte { display: grid; grid-template-columns: minmax(150px, 220px) 1fr 64px; align-items: center; gap: 1rem;
  padding: .6rem 0; border-bottom: 1px solid #232325; }
.aporte:last-child { border-bottom: 0; }
.aporte .nombre { font-size: .98rem; font-weight: 500; color: #E5E5EA; }
.aporte .pista { position: relative; height: 14px; }
.aporte .pista::before { content: ""; position: absolute; left: 50%; top: -6px; bottom: -6px; width: 1px; background: #3A3A3C; }
.aporte .barra-v { position: absolute; top: 1px; bottom: 1px; border-radius: 4px; width: calc(var(--ancho) * 1%);
  animation: crece .65s cubic-bezier(.2,.8,.2,1) both; animation-delay: calc(var(--i) * 45ms); }
.aporte .barra-v.sube { left: 50%; background: var(--sube); transform-origin: left center; }
.aporte .barra-v.baja { right: 50%; background: var(--baja); transform-origin: right center; }
@keyframes crece { from { transform: scaleX(0); } }
.aporte .valor { text-align: right; font-weight: 600; font-variant-numeric: tabular-nums; font-size: .98rem; }
.aporte .valor.sube { color: var(--sube); } .aporte .valor.baja { color: var(--baja); }
.destacados { display: grid; gap: 1rem; }
.destacado { background: var(--papel); border: 1px solid var(--linea); border-radius: 20px; padding: 1.2rem 1.3rem; }
.destacado .titulo { font-size: .88rem; color: var(--suave); margin: 0 0 .3rem; }
.destacado .fuerte { font-family: var(--titulo); font-weight: 650; font-size: 1.3rem; letter-spacing: -.02em;
  line-height: 1.2; color: #fff; margin: 0; }
.destacado .puntos { font-weight: 650; font-variant-numeric: tabular-nums; }
.destacado.sube .puntos { color: var(--sube); } .destacado.baja .puntos { color: var(--baja); }

/* Escenarios */
.st-key-escenarios { background: var(--papel); border: 1px solid var(--linea); border-radius: 28px;
  padding: 1.6rem 1.8rem 1.2rem; margin-top: .6rem; }
.lectura-escenario { margin: .4rem 0 .9rem !important; color: #C7C7CC; font-size: 1rem; line-height: 1.5; }
.lectura-escenario b { color: #fff; font-variant-numeric: tabular-nums; }

/* Cifras del modelo */
.cifras { display: grid; grid-template-columns: repeat(3, 1fr); margin: 1rem 0 1.8rem;
  border-top: 1px solid var(--linea); border-bottom: 1px solid var(--linea); }
.cifras .cifra-modelo { padding: 1.7rem 1.5rem 1.7rem 0; }
.cifras .cifra-modelo + .cifra-modelo { padding-left: 1.6rem; border-left: 1px solid var(--linea); }
.cifra-modelo .grande { font-family: var(--titulo); font-weight: 700; font-size: clamp(2.6rem, 4.4vw, 3.6rem);
  letter-spacing: -.045em; line-height: 1; color: #fff; font-variant-numeric: tabular-nums; }
.cifra-modelo .grande small { font-size: 1.05rem; font-weight: 500; letter-spacing: 0; color: var(--suave); margin-left: .4rem; }
.cifra-modelo .titulo { font-weight: 600; margin: .7rem 0 .2rem; color: #fff; }
.cifra-modelo .detalle { font-size: .9rem; color: var(--suave); line-height: 1.45; margin: 0; }
.limites { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.3rem 2.6rem; margin: 0; padding: 0; list-style: none; }
.limites li { position: relative; padding-left: 1.4rem; color: #C7C7CC; line-height: 1.5; font-size: .98rem; }
.limites li::before { content: ""; position: absolute; left: 0; top: .55em; width: .55rem; height: .55rem;
  border-radius: 50%; background: var(--azul); box-shadow: 0 0 10px rgba(21,97,240,.8); }
.pie { margin-top: 3.5rem; padding-top: 1.2rem; border-top: 1px solid var(--linea); color: #636366; font-size: .88rem; text-align: center; }

[data-testid="stElementToolbar"] { display: none !important; }

/* Botón de tema */
.st-key-tema { position: fixed; top: 7px; right: max(1rem, calc((100vw - 1180px) / 2 + 2rem)); z-index: 1001;
  width: auto; gap: 0; }
.st-key-tema button { width: 38px; height: 38px; min-height: 0; padding: 0; border-radius: 50%;
  background: var(--papel); border: 1px solid var(--linea); color: var(--tinta);
  transition: transform .2s, border-color .2s; }
.st-key-tema button:hover { transform: rotate(18deg) scale(1.06); border-color: var(--azul-claro); color: var(--tinta); }
.st-key-tema button p, .st-key-tema button span { color: var(--tinta); font-size: 1.15rem; }

/* Puntaje flotante */
.flotante { position: fixed; right: 1.4rem; bottom: 1.4rem; z-index: 998; display: flex; align-items: center; gap: .8rem;
  padding: .5rem .5rem .5rem 1.15rem; border-radius: 999px; text-decoration: none !important;
  background: rgba(28,28,30,.84); backdrop-filter: saturate(180%) blur(18px); -webkit-backdrop-filter: saturate(180%) blur(18px);
  border: 1px solid rgba(91,155,255,.45); box-shadow: 0 14px 44px -10px rgba(21,97,240,.75);
  animation: emerge .7s cubic-bezier(.2,.9,.3,1.2) .6s both; transition: transform .25s; }
.flotante:hover { transform: translateY(-3px); }
.flotante small { font-size: .78rem; line-height: 1.15; color: #BBD4FF; text-align: right; font-weight: 500; }
.flotante b { background: #1561F0; color: #fff; font-size: 1.8rem; font-weight: 700; letter-spacing: -.03em;
  padding: .08rem 1rem; border-radius: 999px; font-variant-numeric: tabular-nums; min-width: 4.2rem; text-align: center; }
.flotante.pulso-a b { animation: pop-a .55s cubic-bezier(.2,1.4,.4,1); }
.flotante.pulso-b b { animation: pop-b .55s cubic-bezier(.2,1.4,.4,1); }
@keyframes pop-a { from { transform: scale(.72); } }
@keyframes pop-b { from { transform: scale(.72); } }
@keyframes emerge { from { opacity: 0; transform: translateY(28px) scale(.9); } }

@media (max-width: 900px) {
  .block-container { padding: 4.4rem 1rem 3rem; }
  .nav-interior { padding: 0 1rem; grid-template-columns: 1fr auto; }
  .nav .enlaces { display: none; }
  .flotante { right: .8rem; bottom: .8rem; padding-left: .95rem; }
  .flotante b { font-size: 1.5rem; }
  .datos { grid-template-columns: 1fr; gap: .8rem; }
  .datos > div + div { border-left: 0; border-top: 1px solid var(--linea); padding-top: 1rem; }
  .aporte { grid-template-columns: 1fr 56px; }
  .aporte .pista { grid-column: 1 / -1; grid-row: 2; }
  .cifras { grid-template-columns: 1fr; }
  .cifras .cifra-modelo + .cifra-modelo { padding-left: 0; border-left: 0; border-top: 1px solid var(--linea); }
  .limites { grid-template-columns: 1fr; }
  .st-key-hoja, .st-key-escenarios { padding: 1.2rem 1.1rem; }
  .seccion { padding-top: 3.6rem; }
}
@media (prefers-reduced-motion: reduce) {
  .cifra, .trazo, .relleno, .banda, .esfera, .flota, .aureola, .guia, .nav .vivo::before, .aporte .barra-v, .escena::before, .flotante, .flotante b { animation: none !important; }
  .trazo { stroke-dashoffset: 0; }
}
</style>
"""

CSS_CLARO = """
<style>
:root { --fondo: #FFFFFF; --papel: #F5F5F7; --tinta: #1D1D1F; --suave: #6E6E73; --linea: #E5E5EA;
  --sube: #1F9D4C; --baja: #E0344A; --azul-claro: #1561F0; }
.stApp { background: #FFFFFF; }
.nav { background: rgba(255,255,255,.8); }
.nav .enlaces a { color: #424245; }
.nav .enlaces a:hover { color: #000; background: #F2F2F7; }
.nav .enlaces a:first-child { background: #EDEDF0; color: #000; }
.nav .vivo { background: rgba(21,97,240,.08); border-color: rgba(21,97,240,.4); box-shadow: 0 0 22px -6px rgba(21,97,240,.5); color: #1450C8; }
.nav .vivo::before { background: #1561F0; box-shadow: 0 0 8px rgba(21,97,240,.8); }
.hero h1, .seccion h2 { color: #1D1D1F; }
.datos b, .ecuacion .valor, .cifra-modelo .grande, .cifra-modelo .titulo,
.grupo-titulo h3, .destacado .fuerte, .lectura-escenario b { color: #1D1D1F; }
.datos b.sube, .ecuacion .valor.sube { color: var(--sube); }
.datos b.baja, .ecuacion .valor.baja { color: var(--baja); }
.escena::before { background: radial-gradient(50% 50% at 50% 66%, rgba(21,97,240,.16), rgba(21,97,240,.04) 50%, transparent 72%); }
.escena .eje { fill: #86868B; } .escena .etiqueta-prom { fill: #6E6E73; }
.escena .etiqueta-est { fill: #1D1D1F; } .escena .etiqueta-rango { fill: #1561F0; }
.escena .trazo { stroke: #1561F0; }
.escena line[stroke="#3A3A3C"] { stroke: #D2D2D7; }
.escena line[stroke="#48484A"] { stroke: #C7C7CC; }
.st-key-hoja, .st-key-escenarios { background: #F5F5F7; }
.st-key-hoja [data-baseweb="select"] > div, .st-key-hoja [data-baseweb="input"] { background: #FFFFFF; }
.st-key-hoja label p, .st-key-escenarios label p { color: #424245; }
.grupo-titulo .icono { background: rgba(21,97,240,.1); color: #1561F0; }
.etiqueta { background: rgba(21,97,240,.1); color: #1450C8; }
.etiqueta.tenue { background: #E5E5EA; color: #6E6E73; }
.ecuacion .signo { color: #C7C7CC; }
.aporte { border-bottom-color: #E5E5EA; }
.aporte .nombre { color: #1D1D1F; }
.aporte .pista::before { background: #D2D2D7; }
.destacado { background: #F5F5F7; }
.lectura-escenario, .limites li { color: #424245; }
.limites li::before { box-shadow: 0 0 8px rgba(21,97,240,.45); }
.aviso, .pie { color: #86868B; }
.flotante { background: rgba(255,255,255,.88); border-color: rgba(21,97,240,.35); box-shadow: 0 14px 44px -12px rgba(21,97,240,.45); }
.flotante small { color: #1450C8; }
.st-key-tema button { background: #F5F5F7; }
</style>
"""

CSS_OSCURO = """
<style>
.stApp { color: #F5F5F7; }
.st-key-hoja [data-testid="stSelectbox"] [role="group"], .st-key-hoja [data-testid="stNumberInputContainer"] {
  background: #262628 !important; border-color: #3A3A3C !important; }
.st-key-hoja [data-testid="stSelectbox"] input, .st-key-hoja [data-testid="stNumberInputField"] {
  background: transparent !important; color: #F5F5F7 !important; -webkit-text-fill-color: #F5F5F7; }
.st-key-hoja [data-testid="stSelectbox"] svg, .st-key-hoja [data-testid="stNumberInput"] svg { color: #C7C7CC; fill: #C7C7CC; }
.st-key-hoja [data-testid="stNumberInput"] button { background: #262628 !important; color: #F5F5F7 !important; border-color: #3A3A3C !important; }
button[data-variant="segmented_control"], button[data-variant="pills"] {
  background: #262628 !important; color: #F5F5F7 !important; border-color: #3A3A3C !important; }
button[data-variant="segmented_control"] *, button[data-variant="pills"] * { color: inherit !important; }
button[data-variant="segmented_control"][aria-checked="true"], button[data-variant="segmented_control"][data-selected="true"],
button[data-variant="pills"][data-selected="true"], button[data-variant="pills"][aria-pressed="true"] {
  background: rgba(21,97,240,.3) !important; color: #A9C8FF !important; border-color: #1561F0 !important; }
[data-testid="stSlider"] [data-testid="stSliderThumbValue"], [data-testid="stSlider"] [data-testid="stSliderTickBar"] * { color: #9DC1FF !important; }
[data-testid="stCheckbox"] label:not([data-selected="true"]) > div:first-of-type { background: #48484A !important; }
.react-aria-Popover, [data-testid="stSelectboxVirtualDropdown"], [role="listbox"] {
  background: #1C1C1E !important; color: #F5F5F7 !important; border-color: #3A3A3C !important; }
[role="listbox"] [role="option"], [role="listbox"] [role="option"] * { color: #F5F5F7 !important; background: transparent; }
[role="listbox"] [role="option"][data-focused="true"], [role="listbox"] [role="option"]:hover { background: #2B2B2D !important; }
[data-testid="stTooltipContent"] { background: #2B2B2D !important; color: #F5F5F7 !important; }
.st-key-hoja [data-testid="stTooltipIcon"] svg { color: #86868B; }
</style>
"""

ICONOS = {
    "colegio": '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>',
    "estudiante": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
    "hogar": '<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/>',
}

ENLACES = [("inicio", "Estimador"), ("caso", "El caso"), ("factores", "Factores"),
           ("escenarios", "Escenarios"), ("modelo", "El modelo")]


def _html(codigo: str) -> None:
    lineas = [l.strip() for l in codigo.splitlines() if l.strip()]
    st.markdown("\n".join(lineas), unsafe_allow_html=True)


def inyectar(tema: str) -> None:
    st.markdown(CSS + (CSS_CLARO if tema == "claro" else CSS_OSCURO), unsafe_allow_html=True)


def barra_superior() -> None:
    enlaces = "".join(f'<a href="#{ancla}" target="_self">{texto}</a>' for ancla, texto in ENLACES)
    _html(f"""
<nav class="nav" aria-label="Secciones">
  <div class="nav-interior">
    <div class="marca">
      <svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="11" fill="#1561F0"/>
        <path d="M5 29 15 13l6 9 4-5 10 12z" fill="#fff" opacity=".92"/></svg>
      Estimador Saber 11
    </div>
    <div class="enlaces">{enlaces}</div>
    <div></div>
  </div>
</nav>""")


def flotante(estimado: float, pulso: str) -> None:
    """Burbuja con el puntaje que acompaña al usuario mientras recorre la página."""
    _html(f'''
<a class="flotante pulso-{pulso}" href="#inicio" target="_self" aria-label="Puntaje estimado {round(estimado)}, volver al inicio">
  <small>Puntaje<br>estimado</small><b>{round(estimado)}</b>
</a>''')


def titulo_grupo(clave: str, titulo: str, texto: str) -> None:
    _html(f"""
<div class="grupo-titulo">
  <div class="icono"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONOS[clave]}</svg></div>
  <div><h3>{titulo}</h3><p>{texto}</p></div>
</div>""")


def etiquetas(items: list[tuple[str, bool]]) -> None:
    chips = "".join(f'<span class="etiqueta{" tenue" if tenue else ""}">{texto}</span>'
                    for texto, tenue in items)
    _html(f'<div class="etiquetas">{chips}</div>')


def nota(texto: str) -> None:
    _html(f'<p class="nota">{texto}</p>')


def _escena(distribucion: list[tuple[int, int]], estimado: float, promedio: float,
            bajo: float, alto: float) -> str:
    """Silueta de la distribución de puntajes con la estimación como esfera brillante."""
    desde, hasta = 100, 450
    ancho, x0, base, alto_max = 840, 30, 280, 215
    datos = [(c, n) for c, n in distribucion if desde <= c < hasta]
    pico = max(n for _, n in datos) or 1
    x = lambda v: x0 + (min(max(v, desde), hasta) - desde) / (hasta - desde) * ancho
    puntos = [(x(c + 5), base - n / pico * alto_max) for c, n in datos]
    puntos = [(x(desde), base), *puntos, (x(hasta), base)]

    camino = f"M{puntos[0][0]:.1f},{puntos[0][1]:.1f}"
    for i in range(len(puntos) - 1):
        p0, p1, p2 = puntos[max(i - 1, 0)], puntos[i], puntos[i + 1]
        p3 = puntos[min(i + 2, len(puntos) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(p1[1] + (p2[1] - p0[1]) / 6, base))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(p2[1] - (p3[1] - p1[1]) / 6, base))
        camino += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    relleno = f"{camino} L{x(hasta):.1f},{base} L{x(desde):.1f},{base} Z"

    xs = [p[0] for p in puntos]
    ys = [p[1] for p in puntos]
    xe, xp = x(estimado), x(promedio)
    ye = min(base, max(0, _interpolar(xs, ys, xe)))
    xb, xa = x(bajo), x(alto)
    marcas = "".join(
        f'<text class="eje" x="{x(v):.1f}" y="{base + 26}" text-anchor="middle">{v}</text>'
        f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{base}" y2="{base + 6}" stroke="#48484A"/>'
        for v in (100, 200, 300, 400))
    ancla_est = "middle"
    return f"""
<svg viewBox="0 0 900 350" role="img" aria-label="Distribución de puntajes de la región y posición de la estimación">
  <defs>
    <linearGradient id="monte" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2F7BFF" stop-opacity=".55"/><stop offset="1" stop-color="#1561F0" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="borde" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#5B9BFF" stop-opacity=".25"/><stop offset=".5" stop-color="#7FAEFF"/>
      <stop offset="1" stop-color="#5B9BFF" stop-opacity=".25"/>
    </linearGradient>
    <radialGradient id="esfera" cx=".35" cy=".3" r=".8">
      <stop offset="0" stop-color="#CFE0FF"/><stop offset=".35" stop-color="#3B82F7"/><stop offset="1" stop-color="#0A3A9C"/>
    </radialGradient>
    <filter id="brillo" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="9"/></filter>
    <linearGradient id="guia" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#5B9BFF" stop-opacity=".9"/><stop offset="1" stop-color="#5B9BFF" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect class="banda" x="{xb:.1f}" y="40" width="{max(xa - xb, 2):.1f}" height="{base - 40}" rx="14" fill="#2F7BFF" opacity=".10"/>
  <path class="relleno" d="{relleno}" fill="url(#monte)"/>
  <path class="trazo" pathLength="1" d="{camino}" fill="none" stroke="url(#borde)" stroke-width="2.4" stroke-linejoin="round"/>
  <line x1="{x0}" x2="{x0 + ancho}" y1="{base}" y2="{base}" stroke="#3A3A3C"/>
  {marcas}
  <line class="guia" x1="{xe:.1f}" x2="{xe:.1f}" y1="{ye:.1f}" y2="{base}" stroke="url(#guia)" stroke-width="1.6" stroke-dasharray="3 5"/>
  <path d="M{xp:.1f},{base + 36} l-5,8 h10z" fill="#A1A1A6"/>
  <text class="etiqueta-prom" x="{xp:.1f}" y="{base + 62}" text-anchor="middle">Promedio de la región ({round(promedio)})</text>
  <g class="esfera"><g class="flota">
    <circle class="aureola" cx="{xe:.1f}" cy="{ye:.1f}" r="15" fill="#3B82F7"/>
    <circle cx="{xe:.1f}" cy="{ye:.1f}" r="22" fill="#2F7BFF" opacity=".75" filter="url(#brillo)"/>
    <circle cx="{xe:.1f}" cy="{ye:.1f}" r="16" fill="url(#esfera)"/>
    <text class="etiqueta-est" x="{xe:.1f}" y="{ye - 34:.1f}" text-anchor="{ancla_est}">Estimado {round(estimado)}</text>
    <text class="etiqueta-rango" x="{xe:.1f}" y="{ye - 54:.1f}" text-anchor="{ancla_est}">Rango probable {round(bajo)} a {round(alto)}</text>
  </g></g>
</svg>"""


def _interpolar(xs: list[float], ys: list[float], x: float) -> float:
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / ((xs[i + 1] - xs[i]) or 1)
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def hero(estimado: float, promedio: float, error: float, percentil: int,
         distribucion: list[tuple[int, int]]) -> None:
    dif = estimado - promedio
    clase = "sube" if dif >= 0 else "baja"
    bajo, alto = max(estimado - error, 0), min(estimado + error, 500)
    _html(f"""
<section class="hero" id="inicio">
  <h1><span class="cifra" style="--meta:{round(estimado)}" aria-hidden="true"></span> puntos<br>
    <span class="tenue">de 500 posibles.</span></h1>
  <span style="position:absolute;left:-9999px">{round(estimado)} puntos de 500</span>
  <p class="bajada">Es lo que el modelo estima para un estudiante con este perfil. Cambia el caso
  más abajo y el puntaje se actualiza al instante.</p>
  <div class="escena">{_escena(distribucion, estimado, promedio, bajo, alto)}</div>
  <div class="datos">
    <div><b class="{clase}">{numero(dif, 0, signo=True)}</b><span>puntos frente al promedio de la región</span></div>
    <div><b>{percentil} %</b><span>de los estudiantes del entrenamiento quedan por debajo</span></div>
    <div><b>{round(bajo)}–{round(alto)}</b><span>rango en el que probablemente queda el puntaje real</span></div>
  </div>
  <p class="aviso">Es una estimación del modelo, no el resultado del examen.</p>
</section>""")


def seccion(titulo: str, texto: str, ancla: str = "") -> None:
    identificador = f' id="{ancla}"' if ancla else ""
    primera, _, resto = titulo.partition("|")
    union = "" if resto.startswith(",") else " "
    cuerpo = f'{primera}{union}<span class="tenue">{resto}</span>' if resto else primera
    _html(f'<div class="seccion"{identificador}><h2>{cuerpo}</h2><p>{texto}</p></div>')


def ecuacion(base: float, suma: float, estimado: float) -> None:
    clase = "sube" if suma >= 0 else "baja"
    _html(f"""
<div class="ecuacion">
  <div class="termino"><span class="valor">{round(base)}</span><span class="nombre">Punto de partida (el promedio)</span></div>
  <span class="signo">{"+" if suma >= 0 else MENOS}</span>
  <div class="termino"><span class="valor {clase}">{numero(abs(suma), 0)}</span><span class="nombre">Lo que suman las respuestas</span></div>
  <span class="signo">=</span>
  <div class="termino"><span class="valor">{round(estimado)}</span><span class="nombre">Puntaje estimado</span></div>
</div>""")


def barras_aportes(aportes: list[tuple[str, float]]) -> None:
    maximo = max(abs(p) for _, p in aportes) or 1
    filas = ""
    for i, (grupo, puntos) in enumerate(aportes):
        clase = "sube" if puntos >= 0 else "baja"
        ancho = abs(puntos) / maximo * 50
        filas += f"""
<div class="aporte" style="--i:{i}">
  <span class="nombre">{grupo}</span>
  <span class="pista"><i class="barra-v {clase}" style="--ancho:{ancho:.1f}"></i></span>
  <span class="valor {clase}">{numero(puntos, 1, signo=True)}</span>
</div>"""
    _html(f'<div class="aportes">{filas}</div>')


def destacados(sube: tuple[str, float], baja: tuple[str, float]) -> None:
    _html(f"""
<div class="destacados">
  <div class="destacado sube"><p class="titulo">Lo que más suma</p>
    <p class="fuerte">{sube[0]} <span class="puntos">{numero(sube[1], 1, signo=True)}</span></p></div>
  <div class="destacado baja"><p class="titulo">Lo que más resta</p>
    <p class="fuerte">{baja[0]} <span class="puntos">{numero(baja[1], 1, signo=True)}</span></p></div>
</div>""")


def lectura_escenario(texto: str) -> None:
    _html(f'<p class="lectura-escenario">{texto}</p>')


def cifras_modelo(r2: float, mae: float, r2_temporal: float) -> None:
    _html(f"""
<div class="cifras">
  <div class="cifra-modelo"><div class="grande">{numero(r2, 3)}</div><p class="titulo">R² en test</p>
    <p class="detalle">Proporción de la variación del puntaje que explica el modelo.</p></div>
  <div class="cifra-modelo"><div class="grande">{numero(mae, 1)}<small>puntos</small></div><p class="titulo">Error promedio</p>
    <p class="detalle">Cuánto se equivoca el modelo, en promedio, en estudiantes que no vio.</p></div>
  <div class="cifra-modelo"><div class="grande">{numero(r2_temporal, 3)}</div><p class="titulo">R² en años nuevos</p>
    <p class="detalle">Entrenado con años anteriores y evaluado en 2022.</p></div>
</div>""")


def limites(items: list[str]) -> None:
    lista = "".join(f"<li>{t}</li>" for t in items)
    _html(f'<ul class="limites">{lista}</ul>')


def pie(texto: str) -> None:
    _html(f'<div class="pie">{texto}</div>')
