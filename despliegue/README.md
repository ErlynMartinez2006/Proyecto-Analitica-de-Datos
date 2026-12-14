# Despliegue

Interfaz en Streamlit para usar el modelo final (`modelamientos/modelo_final.joblib`): el usuario
describe el colegio, al estudiante y su hogar, y recibe el puntaje global estimado, qué grupos de
variables lo suben o lo bajan (contribuciones de LightGBM) y cómo cambiaría al variar una respuesta.

* `app.py`: la interfaz
* `prediccion.py`: convierte las respuestas en la fila de variables del modelo, con las codificaciones de `src/preparacion.py` y los promedios del colegio de `src/variables.py`
* `preparar_datos.py`: genera `datos/colegios.csv` (características y promedios de cada colegio, calculados con train) y `datos/parametros.json` (valores de relleno, promedios globales, distribución del puntaje y métricas)
* `requirements.txt`: dependencias de la interfaz, con las versiones exactas con las que se guardó el modelo

El tema visual está en `.streamlit/config.toml` y la versión de Python en `.python-version` (los dos en la raíz).

## Ejecutar en local

Desde la raíz del proyecto:

```
pip install -r despliegue/requirements.txt
streamlit run despliegue/app.py
```

Si se vuelve a entrenar el modelo o a ejecutar `cuadernillos/03`, hay que regenerar los datos de la interfaz:
`python despliegue/preparar_datos.py` (necesita `data/entrenamiento/` y `data/modificado/`).

## Desplegar en Render

El archivo `render.yaml` de la raíz ya define el servicio:

1. Subir el repositorio a GitHub (incluye `modelo_final.joblib`, de 0,6 MB, y `despliegue/datos/`).
2. En Render: **New > Blueprint**, elegir el repositorio y confirmar.

O, como **Web Service** manual, con el directorio raíz del repositorio:

* Build command: `pip install -r despliegue/requirements.txt`
* Start command: `streamlit run despliegue/app.py --server.port $PORT --server.address 0.0.0.0`

El plan gratuito de Render apaga el servicio tras unos minutos sin visitas; la primera carga después tarda cerca de un minuto.
