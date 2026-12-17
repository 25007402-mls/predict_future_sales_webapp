# Web app de ventas: Predict Future Sales

Web app en **Streamlit** para el equipo de negocio: un Dashboard con la
analítica de las ventas históricas y una sección de Predicción que estima
las ventas mensuales (`item_cnt_month`) de un producto en una tienda
usando el API de predicción.

- API: https://github.com/25007402-mls/predict_future_sales_api
- Entrenamiento (Proyectos #1 y #2):
  https://github.com/25007402-mls/Predict_Future_Sales_25007402

La web app **no carga el modelo**: solo lo usa a través del API.

## Cómo ejecutarla

```bash
cd predict_future_sales_webapp
pip install -r requirements.txt
streamlit run app.py                 # http://localhost:8501
```

- En Windows, si el sistema bloquea `streamlit.exe`, usar
  `python -m streamlit run app.py`.
- La URL del API se configura en `core/config.py` o con la variable de
  entorno `SALES_API_URL` (por defecto `http://127.0.0.1:8000`).
- El Dashboard funciona sin el API; la Predicción lo necesita corriendo.

## Dashboard

- **Filtros** (fila superior): tienda y categoría de producto (selección
  múltiple) y rango de meses.
- **KPIs**: unidades vendidas, ingresos, ventas mensuales promedio, y la
  tienda y el producto con más ventas. Con filtros activos, cada KPI
  muestra su variación porcentual contra el total.
- **Gráficas**: evolución mensual, ventas por tienda, ventas por
  categoría, top 10 productos, heatmap tienda x mes y estacionalidad
  (unidades e ingresos en dos paneles, sin doble eje Y).
- **Tabla desplegable** con los datos filtrados por mes, tienda y
  categoría.
- Tema claro u oscuro (menú ⋮ > Settings); las gráficas cambian de
  paleta según el tema.

## Datos

`sales_train.csv` (~95 MB) supera el límite de GitHub y no se sube.
`data/` trae resúmenes ligeros generados con:

```bash
python scripts/generar_datos.py ../Predict_Future_Sales/data/raw
```

| Archivo | Contenido |
|---|---|
| `ventas_mensuales.csv.gz` | Unidades, ingresos (rublos) y precio por mes, tienda y producto |
| `tiendas.csv` | ID, nombre (ruso), ciudad (español) y si está en `test.csv` |
| `productos.csv.gz` | ID, nombre (ruso) y categoría |
| `categorias.csv` | ID, nombre en español y grupo |

Se aplica la misma limpieza del EDA: tiendas duplicadas unificadas
(0→57, 1→58, 11→10), sin precios mayores a 100,000 ni cantidades
diarias mayores a 1,000, y precios ≤ 0 reemplazados por la mediana.

## Estructura

```
app.py                  # Entrada: configuración de página, menú y vista activa
.streamlit/config.toml  # Tema claro y oscuro
core/config.py          # Rutas, URL del API, menú, nombres en español
services/               # Carga de datos y cliente del API (no dibujan)
components/             # Menú, filtros, KPIs, gráficas, formularios
views/                  # Pantallas: Dashboard y Predicción
data/                   # Datos agregados para el dashboard
scripts/                # Generación de los datos agregados
```
