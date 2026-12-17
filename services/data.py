"""Carga de datos (con caché), filtros y agregaciones del Dashboard.

Regla de capas: aquí se obtienen y resumen datos; no se dibuja nada.
``@st.cache_data`` guarda el resultado de las lecturas: Streamlit vuelve a
ejecutar todo el script en cada clic, y sin caché leería los archivos cada
vez.
"""

import pandas as pd  # tablas de datos
import streamlit as st  # solo para la caché

from core.config import (
    CATEGORIAS_PATH,
    MESES,
    PRODUCTOS_PATH,
    TIENDAS_PATH,
    VENTAS_PATH,
)


# ------------------------------------------------------------ lecturas
@st.cache_data(show_spinner="Cargando ventas...")
def cargar_ventas() -> pd.DataFrame:
    """Ventas mensuales por tienda y producto, con su grupo de categoría.

    Returns:
        date_block_num, shop_id, item_id, unidades, ingresos, precio,
        item_category_id y grupo.
    """
    ventas = pd.read_csv(VENTAS_PATH)
    # Categoría de cada producto y grupo de cada categoría
    productos = cargar_productos()[["item_id", "item_category_id"]]
    grupos = cargar_categorias()[["item_category_id", "grupo"]]
    ventas = ventas.merge(productos, on="item_id").merge(
        grupos, on="item_category_id"
    )
    return ventas


@st.cache_data
def cargar_tiendas() -> pd.DataFrame:
    """Tiendas vigentes: shop_id, tienda (ruso), ciudad y en_test."""
    tiendas = pd.read_csv(TIENDAS_PATH)
    # Etiqueta para negocio: ID, ciudad en español y nombre original
    tiendas["etiqueta"] = (
        tiendas["shop_id"].astype(str) + " · " + tiendas["ciudad"]
        + " · " + tiendas["tienda"]
    )
    return tiendas


@st.cache_data
def cargar_productos() -> pd.DataFrame:
    """Productos: item_id, producto (ruso), item_category_id y etiqueta."""
    productos = pd.read_csv(PRODUCTOS_PATH)
    productos["etiqueta"] = (
        productos["item_id"].astype(str) + " · " + productos["producto"]
    )
    return productos


@st.cache_data
def cargar_categorias() -> pd.DataFrame:
    """Categorías: item_category_id, categoria (español) y grupo."""
    return pd.read_csv(CATEGORIAS_PATH)


# ---------------------------------------------------------- calendario
def nombre_mes(mes: int, corto: bool = True) -> str:
    """Nombre del mes consecutivo (0 = enero 2013).

    Args:
        mes: date_block_num.
        corto: True -> "ene 2013"; False -> "enero 2013".

    Returns:
        Texto con el mes y el año.
    """
    nombre = MESES[mes % 12]
    return f"{nombre[:3] if corto else nombre} {2013 + mes // 12}"


# -------------------------------------------------------------- filtros
def filtrar(
    ventas: pd.DataFrame,
    tiendas: list[int],
    grupos: list[str],
    rango_meses: tuple[int, int],
) -> pd.DataFrame:
    """Aplica los filtros del Dashboard.

    Args:
        ventas: Resultado de cargar_ventas().
        tiendas: IDs elegidos (lista vacía = todas).
        grupos: Grupos de categoría elegidos (lista vacía = todos).
        rango_meses: Primer y último date_block_num, incluidos.

    Returns:
        Las filas que cumplen los tres filtros.
    """
    filtro = ventas["date_block_num"].between(*rango_meses)
    if tiendas:
        filtro &= ventas["shop_id"].isin(tiendas)
    if grupos:
        filtro &= ventas["grupo"].isin(grupos)
    return ventas[filtro]


# --------------------------------------------------------- agregaciones
def kpis(ventas: pd.DataFrame) -> dict:
    """Indicadores principales.

    Args:
        ventas: Ventas (filtradas o no).

    Returns:
        unidades, ingresos, promedio_mensual (unidades por mes), y la
        tienda y el producto con más unidades (ID y unidades).
    """
    if ventas.empty:
        return {"unidades": 0, "ingresos": 0, "promedio_mensual": 0,
                "tienda_top": None, "tienda_top_unidades": 0,
                "producto_top": None, "producto_top_unidades": 0}
    por_tienda = ventas.groupby("shop_id")["unidades"].sum()
    por_producto = ventas.groupby("item_id")["unidades"].sum()
    return {
        "unidades": int(ventas["unidades"].sum()),
        "ingresos": float(ventas["ingresos"].sum()),
        # Promedio de unidades por mes en el periodo
        "promedio_mensual": float(
            ventas.groupby("date_block_num")["unidades"].sum().mean()
        ),
        "tienda_top": int(por_tienda.idxmax()),
        "tienda_top_unidades": int(por_tienda.max()),
        "producto_top": int(por_producto.idxmax()),
        "producto_top_unidades": int(por_producto.max()),
    }


def por_mes(ventas: pd.DataFrame) -> pd.DataFrame:
    """Unidades e ingresos de cada mes (serie de tiempo)."""
    mensual = ventas.groupby("date_block_num", as_index=False)[
        ["unidades", "ingresos"]
    ].sum()
    # Etiqueta en español para el eje ("ene 2013"); Plotly escribiría
    # los meses en inglés si se usaran fechas
    mensual["mes"] = mensual["date_block_num"].map(nombre_mes)
    return mensual


def por_tienda(ventas: pd.DataFrame) -> pd.DataFrame:
    """Unidades e ingresos por tienda, de menor a mayor."""
    resumen = ventas.groupby("shop_id", as_index=False)[
        ["unidades", "ingresos"]
    ].sum()
    etiquetas = cargar_tiendas().set_index("shop_id")["etiqueta"]
    resumen["tienda"] = resumen["shop_id"].map(etiquetas)
    return resumen.sort_values("unidades")


def por_grupo(ventas: pd.DataFrame) -> pd.DataFrame:
    """Unidades e ingresos por grupo de categoría, de menor a mayor."""
    resumen = ventas.groupby("grupo", as_index=False)[
        ["unidades", "ingresos"]
    ].sum()
    return resumen.sort_values("unidades")


def top_productos(ventas: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Los n productos con más unidades vendidas."""
    resumen = ventas.groupby("item_id", as_index=False)[
        ["unidades", "ingresos"]
    ].sum().nlargest(n, "unidades")
    productos = cargar_productos().set_index("item_id")
    # Nombre recortado para que quepa en la gráfica
    resumen["producto"] = resumen["item_id"].map(
        productos["etiqueta"].str.slice(0, 55)
    )
    return resumen.sort_values("unidades")


def tienda_por_mes(ventas: pd.DataFrame) -> pd.DataFrame:
    """Tabla tienda x mes con las unidades vendidas (para el heatmap)."""
    tabla = ventas.pivot_table(
        index="shop_id", columns="date_block_num", values="unidades",
        aggfunc="sum", fill_value=0,
    )
    etiquetas = cargar_tiendas().set_index("shop_id")["etiqueta"]
    tabla.index = tabla.index.map(lambda s: etiquetas[s][:40])
    tabla.columns = [nombre_mes(m) for m in tabla.columns]
    return tabla


def estacionalidad(ventas: pd.DataFrame) -> pd.DataFrame:
    """Promedio de unidades e ingresos por mes del año (enero a dic.).

    Primero suma cada mes del calendario y luego promedia los meses con
    el mismo nombre (p. ej. los tres eneros).
    """
    mensual = por_mes(ventas).drop(columns="mes")
    mensual["mes_del_anio"] = mensual["date_block_num"] % 12
    resumen = mensual.groupby("mes_del_anio", as_index=False)[
        ["unidades", "ingresos"]
    ].mean()
    resumen["mes"] = resumen["mes_del_anio"].map(
        lambda m: MESES[m].capitalize()
    )
    return resumen


def tabla_detalle(ventas: pd.DataFrame) -> pd.DataFrame:
    """Datos filtrados por mes, tienda y categoría, con nombres en español.

    Se resume a nivel de categoría para que la tabla se pueda revisar
    (a nivel de producto serían más de un millón de filas).
    """
    resumen = ventas.groupby(
        ["date_block_num", "shop_id", "item_category_id"], as_index=False
    )[["unidades", "ingresos"]].sum()
    tiendas = cargar_tiendas().set_index("shop_id")
    categorias = cargar_categorias().set_index("item_category_id")
    return pd.DataFrame({
        "Mes": resumen["date_block_num"].map(nombre_mes),
        "ID tienda": resumen["shop_id"],
        "Ciudad": resumen["shop_id"].map(tiendas["ciudad"]),
        "Tienda": resumen["shop_id"].map(tiendas["tienda"]),
        "Grupo": resumen["item_category_id"].map(categorias["grupo"]),
        "Categoría": resumen["item_category_id"].map(
            categorias["categoria"]
        ),
        "Unidades": resumen["unidades"],
        "Ingresos (₽)": resumen["ingresos"],
    })


# ------------------------------------------------------------ predicción
@st.cache_data
def tiendas_prediccion() -> pd.DataFrame:
    """Las 42 tiendas de test.csv: las vigentes que se pueden predecir."""
    tiendas = cargar_tiendas()
    return tiendas[tiendas["en_test"] == 1].reset_index(drop=True)


@st.cache_data
def productos_del_grupo(grupo: str) -> pd.DataFrame:
    """Productos (item_id y etiqueta) de un grupo de categoría."""
    productos = cargar_productos().merge(
        cargar_categorias(), on="item_category_id"
    )
    del_grupo = productos[productos["grupo"] == grupo]
    return del_grupo[["item_id", "etiqueta"]].reset_index(drop=True)


@st.cache_data
def valores_tipicos() -> dict:
    """Combinación típica: el valor más frecuente de cada selector.

    Returns:
        {"tienda": shop_id, "grupo": grupo, "producto_por_grupo":
        {grupo: item_id más frecuente de ese grupo}}.
    """
    ventas = cargar_ventas()
    tiendas = set(tiendas_prediccion()["shop_id"])
    en_test = ventas[ventas["shop_id"].isin(tiendas)]
    return {
        "tienda": int(en_test["shop_id"].mode().iloc[0]),
        "grupo": str(ventas["grupo"].mode().iloc[0]),
        "producto_por_grupo": {
            grupo: int(filas["item_id"].mode().iloc[0])
            for grupo, filas in ventas.groupby("grupo")
        },
    }


def historial_par(tienda: int, producto: int | None, mes: int) -> dict:
    """Historial que el modelo usa para un par (solo como referencia).

    El pipeline calcula estos valores por su cuenta a partir de su
    historial guardado; aquí se calculan igual desde data/ para que la
    persona vea en qué se basa la predicción.

    Args:
        tienda: shop_id.
        producto: item_id, o None si es "No disponible".
        mes: date_block_num que se predice (34).

    Returns:
        lags: {mes anterior (texto): unidades del par}, ventas_producto:
        unidades del producto en todas las tiendas el mes anterior,
        precio: último precio promedio conocido del producto (o None) y
        meses_desde_lanzamiento (o None si nunca se vendió).
    """
    ventas = cargar_ventas()
    if producto is None:  # producto nuevo: no hay historial
        del_producto = ventas.iloc[0:0]
    else:
        del_producto = ventas[ventas["item_id"] == producto]
    del_par = del_producto[del_producto["shop_id"] == tienda]
    # Unidades del par 1, 2, 3, 6 y 12 meses antes (los lags del modelo)
    por_mes_par = del_par.groupby("date_block_num")["unidades"].sum()
    lags = {
        nombre_mes(mes - k): int(por_mes_par.get(mes - k, 0))
        for k in (1, 2, 3, 6, 12)
    }
    anteriores = del_producto[del_producto["date_block_num"] < mes]
    ventas_producto = int(
        anteriores.loc[
            anteriores["date_block_num"] == mes - 1, "unidades"
        ].sum()
    )
    precio, lanzamiento = None, None
    if not anteriores.empty:
        ultimo = anteriores["date_block_num"].max()
        # Promedio de los precios de las tiendas en el último mes vendido
        precio = float(
            anteriores.loc[
                anteriores["date_block_num"] == ultimo, "precio"
            ].mean()
        )
        lanzamiento = int(mes - anteriores["date_block_num"].min())
    return {
        "lags": lags,
        "ventas_producto": ventas_producto,
        "precio": precio,
        "meses_desde_lanzamiento": lanzamiento,
    }
