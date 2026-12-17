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

## Predicción

Necesita el API corriendo. Las variables de entrada del modelo son
**tienda**, **producto** y **mes** (`shop_id`, `item_id`,
`date_block_num`).

- **Una combinación**: formulario con secciones plegables (tienda y
  producto, mes a predecir, historial de ventas y precio). El botón
  verde "Predecir" llama a `/predict_one_row` y muestra un modal con las
  unidades estimadas, la fecha y hora (`dd/mm/aaaa - HH:mm:ss`) y el UUID.
- **Varias combinaciones**: matriz donde cada fila es una variable y cada
  columna un par ("Par 1", "Par 2"...). Botones ➕ (agrega un par típico)
  y ➖ (quita el último), de 1 a 8 pares. "Predecir n pares" llama a
  `/predict_multiple_rows` y muestra un modal con una tabla: par,
  predicción, fecha, UUID y error.
- **Valores iniciales**: la combinación típica (valor más frecuente):
  tienda 31, grupo Películas y su producto más vendido.
- **Controles**: tienda, categoría y producto son listas desplegables con
  búsqueda (se ve el nombre y se envía el ID). El producto tiene la opción
  "No disponible", que se envía como `null`.
- **Decisión sobre los lags**: las ventas de meses anteriores y el precio
  **no se piden** a la persona. El pipeline los calcula solo, con el
  historial de ventas que trae guardado, según la tienda, el producto y
  el mes. La app los muestra como referencia (secciones 3 y 4),
  calculados desde `data/`.
- **Validaciones de coherencia**: solo se ofrecen las 42 tiendas vigentes
  (las de `test.csv`); el producto se elige dentro de su categoría, así
  que no puede quedar uno de otra; el mes está fijo en noviembre 2015,
  el único mes futuro para el modelo.
- **Errores**: mensajes distintos si el API no está corriendo, si tarda
  demasiado (más de 15 s) o si rechaza los datos (422).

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

## Flujo de trabajo con git

Cada etapa se desarrolló en su propia rama, creada a partir de la
anterior, y se revisó con un Pull Request hacia `main`:

`feature/dashboard` → `feature/prediccion` → `feature/ajustes-auditoria`

Al terminar y auditar el proyecto, la última rama se unió a `main`
(merge). Así `main` tiene la **versión final y probada**, que es la que ve
cualquiera que abra el repositorio o lo clone, y las ramas y los Pull
Requests se conservan como historial de cada etapa.
