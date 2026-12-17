"""Piezas de la vista Predicción: selectores, historial, botón y modales.

Los selectores guardan su valor en ``st.session_state`` con una llave
propia (p. ej. ``uno_tienda`` o ``par2_tienda``). Así el valor se conserva
entre clics y la combinación típica se pone solo la primera vez.
"""

from datetime import datetime  # para convertir el formato de la fecha

import pandas as pd  # tablas de datos
import streamlit as st  # framework de la web app

from core.config import (
    CODIGO_NA,
    FORMATO_API,
    FORMATO_PANTALLA,
    MES_A_PREDECIR,
    TEXTO_NA,
    VERDE,
    VERDE_OSCURO,
    nombre_mes,
)


# ------------------------------------------------------------ utilidades
def _valor_inicial(llave: str, valor: object) -> None:
    """Pone el valor típico solo si el selector aún no tiene valor."""
    if llave not in st.session_state:
        st.session_state[llave] = valor


def fecha_legible(timestamp: str) -> str:
    """'2026-12-04 20:10:36' (API) -> '04/12/2026 - 20:10:36'."""
    return datetime.strptime(timestamp, FORMATO_API).strftime(
        FORMATO_PANTALLA
    )


def boton_verde_css(*llaves: str) -> None:
    """Pinta de verde los botones con esas llaves (``.st-key-<llave>``)."""
    selectores = ", ".join(f".st-key-{k} button" for k in llaves)
    hover = ", ".join(f".st-key-{k} button:hover" for k in llaves)
    st.markdown(
        f"""<style>
{selectores} {{
    background-color: {VERDE}; border-color: {VERDE}; color: white;
}}
{hover} {{
    background-color: {VERDE_OSCURO}; border-color: {VERDE_OSCURO};
    color: white;
}}
</style>""",
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------ selectores
def selector_tienda(
    prefijo: str, tiendas: pd.DataFrame, tipica: int, etiqueta: bool
) -> int:
    """Lista desplegable con búsqueda: se ve el nombre, se envía el ID.

    Args:
        prefijo: Inicio de la llave ("uno" o "par1", "par2"...).
        tiendas: Tiendas permitidas (shop_id y etiqueta).
        tipica: shop_id inicial.
        etiqueta: False para ocultar el título (columnas de la matriz).

    Returns:
        El shop_id elegido.
    """
    nombres = tiendas.set_index("shop_id")["etiqueta"]
    llave = f"{prefijo}_tienda"
    _valor_inicial(llave, tipica)
    return st.selectbox(
        "Tienda", [int(s) for s in nombres.index],  # int, no numpy
        format_func=lambda s: nombres[s],
        key=llave, label_visibility="visible" if etiqueta else "collapsed",
        help="Solo las 42 tiendas vigentes que aparecen en test.csv",
    )


def selector_grupo(
    prefijo: str, grupos: list[str], tipico: str, etiqueta: bool
) -> str:
    """Lista del grupo de categoría; filtra la lista de productos."""
    llave = f"{prefijo}_grupo"
    _valor_inicial(llave, tipico)
    return st.selectbox(
        "Categoría del producto", grupos, key=llave,
        label_visibility="visible" if etiqueta else "collapsed",
    )


def selector_producto(
    prefijo: str,
    grupo: str,
    productos: pd.Series,
    tipico: int,
    etiqueta: bool,
) -> int | None:
    """Lista con búsqueda de los productos del grupo, más "No disponible".

    La llave incluye el grupo: al cambiar de grupo la lista vuelve al
    producto típico de ese grupo, así nunca queda un producto de otra
    categoría (validación de coherencia).

    Args:
        prefijo: Inicio de la llave ("uno" o "par1", "par2"...).
        grupo: Grupo de categoría elegido.
        productos: item_id -> etiqueta de los productos del grupo.
        tipico: item_id inicial.
        etiqueta: False para ocultar el título.

    Returns:
        item_id elegido, o None si se eligió "No disponible".
    """
    llave = f"{prefijo}_producto_{grupo}"
    _valor_inicial(llave, tipico)
    elegido = st.selectbox(
        "Producto (escribe para buscar por nombre o ID)",
        [CODIGO_NA, *(int(i) for i in productos.index)],  # int, no numpy
        format_func=lambda i: TEXTO_NA if i == CODIGO_NA else productos[i],
        key=llave, label_visibility="visible" if etiqueta else "collapsed",
    )
    # El código "NA" se convierte en None (null en el JSON)
    return None if elegido == CODIGO_NA else int(elegido)


def selector_mes(prefijo: str, etiqueta: bool) -> int:
    """Mes a predecir: fijo en noviembre 2015 (el único mes futuro)."""
    st.selectbox(
        "Mes a predecir", [MES_A_PREDECIR],
        format_func=lambda m: nombre_mes(m, corto=False),
        key=f"{prefijo}_mes", disabled=True,
        label_visibility="visible" if etiqueta else "collapsed",
        help="El modelo predice noviembre 2015, el mes de test.csv",
    )
    return MES_A_PREDECIR


# -------------------------------------------------------------- historial
def texto_precio(precio: float | None) -> str:
    """Precio en rublos o 'Sin ventas previas'."""
    return f"₽ {precio:,.2f}" if precio is not None else "Sin ventas previas"


def texto_lanzamiento(meses: int | None) -> str:
    """Meses desde la primera venta o 'Producto nuevo'."""
    return f"{meses} meses" if meses is not None else "Producto nuevo"


def mostrar_historial(historial: dict) -> None:
    """Tarjetas con las ventas pasadas del par (formulario de uno)."""
    columnas = st.columns(len(historial["lags"]) + 1)
    for columna, (mes, unidades) in zip(columnas, historial["lags"].items()):
        columna.metric(f"Par en {mes}", f"{unidades:,}", border=True)
    columnas[-1].metric(
        "Producto, todas las tiendas",
        f"{historial['ventas_producto']:,}", border=True,
        help="Unidades del producto en todas las tiendas el mes anterior",
    )


def mostrar_precio(historial: dict) -> None:
    """Tarjetas de último precio y antigüedad del producto."""
    col1, col2 = st.columns(2)
    col1.metric("Último precio conocido",
                texto_precio(historial["precio"]), border=True)
    col2.metric("Tiempo desde la primera venta",
                texto_lanzamiento(historial["meses_desde_lanzamiento"]),
                border=True)


# ---------------------------------------------------------------- modales
@st.dialog("Resultado de la predicción")
def modal_uno(resultado: dict, tienda: str, producto: str) -> None:
    """Modal con la predicción, la fecha y hora legible y el UUID."""
    st.metric(
        f"Ventas estimadas para {nombre_mes(MES_A_PREDECIR, corto=False)}",
        f"{resultado['item_cnt_month']:.2f} unidades",
    )
    st.markdown(f"**Tienda:** {tienda}  \n**Producto:** {producto}")
    st.markdown(
        f"**Fecha y hora:** {fecha_legible(resultado['timestamp'])}  \n"
        f"**UUID:** `{resultado['uuid']}`"
    )


@st.dialog("Resultado de las predicciones", width="large")
def modal_varios(tabla: pd.DataFrame) -> None:
    """Modal con una tabla: par, predicción, fecha, UUID y error."""
    st.dataframe(
        tabla, hide_index=True, width="stretch",
        column_config={
            "Par": st.column_config.TextColumn(width="small"),
            "Tienda": st.column_config.TextColumn(width="medium"),
            "Producto": st.column_config.TextColumn(width="medium"),
            "Predicción (unidades)": st.column_config.NumberColumn(
                format="%.2f", width="small"
            ),
            "Fecha": st.column_config.TextColumn(width="small"),
            "UUID": st.column_config.TextColumn(width="medium"),
            "Error": st.column_config.TextColumn(width="small"),
        },
    )
