"""Tarjetas de KPIs del Dashboard.

Con filtros activos, cada tarjeta muestra la variación porcentual del
valor filtrado contra el mismo valor sin filtros (el total).
"""

import streamlit as st  # framework de la web app


def _numero(valor: float) -> str:
    """12345.6 -> '12,346'."""
    return f"{valor:,.0f}"


def _rublos(valor: float) -> str:
    """Ingresos en millones de rublos: 3398620182 -> '₽ 3,398.6 M'."""
    return f"₽ {valor / 1e6:,.1f} M"


def mostrar_kpis(
    filtrado: dict,
    referencia: dict | None,
    tienda: str,
    producto: str,
) -> None:
    """Dibuja cinco tarjetas en una fila.

    Args:
        filtrado: KPIs de los datos filtrados (services.data.kpis).
        referencia: Los mismos KPIs sin filtros, para la variación; None
            si no hay filtros activos (no se muestra variación).
        tienda: Nombre de la tienda con más ventas.
        producto: Nombre del producto con más ventas.
    """

    def variacion(clave: str) -> str | None:
        """(filtrado - total) / total, p. ej. "-82.4 % vs. total"."""
        if not referencia or not referencia[clave]:
            return None
        cambio = (filtrado[clave] - referencia[clave]) / referencia[clave]
        return f"{cambio * 100:+.1f} % vs. total"

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric(
        "Unidades vendidas", _numero(filtrado["unidades"]),
        delta=variacion("unidades"), border=True,
    )
    col2.metric(
        "Ingresos", _rublos(filtrado["ingresos"]),
        delta=variacion("ingresos"), border=True,
        help="Precio por unidades vendidas, en rublos",
    )
    col3.metric(
        "Ventas mensuales promedio", _numero(filtrado["promedio_mensual"]),
        delta=variacion("promedio_mensual"), border=True,
        help="Unidades vendidas por mes en el periodo elegido",
    )
    # En tienda y producto top, la variación compara sus unidades con
    # filtros contra sus unidades sin filtros
    col4.metric(
        "Tienda con más ventas",
        " · ".join(tienda.split(" · ")[:2]),  # ID y ciudad
        delta=variacion("tienda_top_unidades"), border=True,
        help=f"{tienda}: {_numero(filtrado['tienda_top_unidades'])} "
             "unidades",
    )
    col5.metric(
        "Producto con más ventas",
        f"ID {producto.split(' · ')[0]}",  # el nombre va en la ayuda
        delta=variacion("producto_top_unidades"), border=True,
        help=f"{producto}: {_numero(filtrado['producto_top_unidades'])} "
             "unidades",
    )
