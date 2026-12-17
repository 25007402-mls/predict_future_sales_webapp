"""Filtros del Dashboard en una fila horizontal arriba."""

import pandas as pd  # tablas de datos
import streamlit as st  # framework de la web app

from services.data import nombre_mes


def filtros_dashboard(
    tiendas: pd.DataFrame, grupos: list[str], meses: list[int]
) -> tuple[list[int], list[str], tuple[int, int]]:
    """Dibuja tienda, categoría y rango de fechas en tres columnas.

    Args:
        tiendas: Tabla de tiendas (shop_id y etiqueta).
        grupos: Grupos de categoría disponibles.
        meses: date_block_num disponibles, en orden.

    Returns:
        Tiendas elegidas, grupos elegidos y (primer mes, último mes).
        Una lista vacía significa "todas".
    """
    etiquetas = tiendas.set_index("shop_id")["etiqueta"]
    col_tienda, col_grupo, col_fecha = st.columns([2, 2, 3])
    with col_tienda:
        sel_tiendas = st.multiselect(
            "Tienda",
            list(etiquetas.index),
            format_func=lambda s: etiquetas[s],  # se ve el nombre
            placeholder="Todas las tiendas",
        )
    with col_grupo:
        sel_grupos = st.multiselect(
            "Categoría de producto",
            grupos,
            placeholder="Todas las categorías",
        )
    with col_fecha:
        rango = st.select_slider(
            "Rango de fechas",
            options=meses,
            value=(meses[0], meses[-1]),  # por defecto, todo el periodo
            format_func=nombre_mes,  # 0 -> "ene 2013"
        )
    return sel_tiendas, sel_grupos, rango
