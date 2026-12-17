"""Gráficas (Plotly) del Dashboard.

Cada función recibe una tabla ya resumida (services/data.py) y devuelve
una figura. Los colores salen del tema activo (claro u oscuro).
"""

import pandas as pd  # tablas de datos
import plotly.express as px  # gráficas rápidas
import plotly.graph_objects as go  # gráficas a la medida
from plotly.subplots import make_subplots  # varios paneles en una figura

from components.estilo import colores, tema_activo


def _estilo(fig: go.Figure, titulo: str, alto: int = 420) -> go.Figure:
    """Aplica el estilo común: fondo transparente, colores del tema."""
    c = colores()
    fig.update_layout(
        title=titulo,
        height=alto,
        template="plotly_dark" if tema_activo() == "dark" else "plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",  # toma el fondo de la app
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=c["texto"],
        margin=dict(l=10, r=10, t=60, b=10),
        separators=".,",  # punto decimal y coma de miles
        hoverlabel=dict(font_size=13),
    )
    fig.update_xaxes(gridcolor=c["rejilla"])
    fig.update_yaxes(gridcolor=c["rejilla"])
    return fig


def _dos_paneles(
    tabla: pd.DataFrame, x: str, titulo: str, tipo: str
) -> go.Figure:
    """Unidades arriba e ingresos abajo (dos paneles, no doble eje Y).

    Args:
        tabla: Debe traer la columna x, "unidades" e "ingresos".
        x: Columna del eje horizontal.
        titulo: Título de la figura.
        tipo: "linea" o "barras".
    """
    c = colores()
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.12,
        subplot_titles=("Unidades vendidas", "Ingresos (₽)"),
    )
    for fila, columna, color in (
        (1, "unidades", c["principal"]),
        (2, "ingresos", c["secundario"]),
    ):
        if tipo == "linea":
            traza = go.Scatter(
                x=tabla[x], y=tabla[columna], mode="lines+markers",
                line=dict(color=color, width=2.5), name=columna,
            )
        else:
            traza = go.Bar(
                x=tabla[x], y=tabla[columna], marker_color=color,
                name=columna,
            )
        fig.add_trace(traza, row=fila, col=1)
    fig.update_layout(showlegend=False)
    fig.update_yaxes(tickformat=",.0f", row=1, col=1)
    fig.update_yaxes(tickformat="~s", row=2, col=1)  # 50M, 100M...
    return _estilo(fig, titulo, alto=520)


def evolucion_mensual(mensual: pd.DataFrame) -> go.Figure:
    """1. Serie de tiempo de unidades e ingresos por mes."""
    fig = _dos_paneles(
        mensual, "mes", "Evolución mensual de las ventas", "linea"
    )
    fig.update_xaxes(tickangle=-45)  # etiquetas inclinadas, caben todas
    return fig


def ventas_por_tienda(resumen: pd.DataFrame) -> go.Figure:
    """2. Barras horizontales ordenadas: unidades por tienda."""
    fig = px.bar(
        resumen, x="unidades", y="tienda", orientation="h",
        labels={"unidades": "Unidades vendidas", "tienda": ""},
        hover_data={"ingresos": ":,.0f"},
        color_discrete_sequence=[colores()["principal"]],
    )
    fig.update_xaxes(tickformat=",.0f")
    return _estilo(
        fig, "Ventas por tienda", alto=max(400, 22 * len(resumen))
    )


def ventas_por_grupo(resumen: pd.DataFrame) -> go.Figure:
    """3a. Barras horizontales: unidades por grupo de categoría."""
    fig = px.bar(
        resumen, x="unidades", y="grupo", orientation="h",
        labels={"unidades": "Unidades vendidas", "grupo": ""},
        hover_data={"ingresos": ":,.0f"},
        color_discrete_sequence=[colores()["principal"]],
    )
    fig.update_xaxes(tickformat=",.0f")
    return _estilo(fig, "Ventas por categoría de producto")


def productos_mas_vendidos(resumen: pd.DataFrame) -> go.Figure:
    """3b. Barras horizontales: los productos con más unidades."""
    fig = px.bar(
        resumen, x="unidades", y="producto", orientation="h",
        labels={"unidades": "Unidades vendidas", "producto": ""},
        hover_data={"ingresos": ":,.0f"},
        color_discrete_sequence=[colores()["secundario"]],
    )
    fig.update_xaxes(tickformat=",.0f")
    return _estilo(fig, f"Top {len(resumen)} productos más vendidos")


def heatmap_tienda_mes(tabla: pd.DataFrame) -> go.Figure:
    """4. Heatmap de unidades por tienda (filas) y mes (columnas)."""
    fig = px.imshow(
        tabla, aspect="auto",
        color_continuous_scale=colores()["escala"],
        labels={"x": "Mes", "y": "Tienda", "color": "Unidades"},
    )
    fig.update_xaxes(side="bottom", tickangle=-45)
    return _estilo(
        fig, "Ventas por tienda y mes", alto=max(450, 20 * len(tabla))
    )


def estacionalidad(resumen: pd.DataFrame) -> go.Figure:
    """5. Promedio de ventas por mes del año (dos paneles)."""
    return _dos_paneles(
        resumen, "mes", "Estacionalidad: promedio de ventas por mes del año",
        "barras",
    )
