"""Vista Dashboard: analítica de las ventas históricas (ene 2013 - oct
2015).

Orden de la pantalla: filtros, KPIs, cinco gráficas (una por fila) y la
tabla desplegable con los datos filtrados. Funciona sin el API.
"""

import streamlit as st  # framework de la web app

from components import charts
from components.filters import filtros_dashboard
from components.kpis import mostrar_kpis
from services import data


def render() -> None:
    """Dibuja el Dashboard completo."""
    st.title("📊 Dashboard de ventas")
    st.caption(
        "Ventas mensuales de enero 2013 a octubre 2015. Los nombres de "
        "tiendas y productos vienen en ruso (dataset original) y se "
        "muestran junto con su ID."
    )

    # Datos (con caché) y opciones de los filtros
    ventas = data.cargar_ventas()
    tiendas = data.cargar_tiendas()
    productos = data.cargar_productos()
    grupos = sorted(data.cargar_categorias()["grupo"].unique())
    meses = sorted(ventas["date_block_num"].unique())

    # ---------------------------------------------------------- filtros
    sel_tiendas, sel_grupos, rango = filtros_dashboard(
        tiendas, grupos, meses
    )
    filtradas = data.filtrar(ventas, sel_tiendas, sel_grupos, rango)
    hay_filtros = bool(sel_tiendas or sel_grupos) or rango != (
        meses[0], meses[-1]
    )
    if filtradas.empty:
        st.warning("No hay ventas con esos filtros. Prueba con otros.")
        return

    # ------------------------------------------------------------- KPIs
    filtrado = data.kpis(filtradas)
    referencia = None
    if hay_filtros:
        referencia = data.kpis(ventas)  # el total, sin filtros
        # La tienda y el producto top se comparan con sus propias
        # unidades sin filtros
        referencia["tienda_top_unidades"] = int(ventas.loc[
            ventas["shop_id"] == filtrado["tienda_top"], "unidades"
        ].sum())
        referencia["producto_top_unidades"] = int(ventas.loc[
            ventas["item_id"] == filtrado["producto_top"], "unidades"
        ].sum())
    nombre_tienda = tiendas.set_index("shop_id")["etiqueta"]
    nombre_producto = productos.set_index("item_id")["etiqueta"]
    mostrar_kpis(
        filtrado,
        referencia,
        tienda=nombre_tienda[filtrado["tienda_top"]],
        producto=nombre_producto[filtrado["producto_top"]],
    )

    # --------------------------------------------- gráficas (una por fila)
    figuras = [
        charts.evolucion_mensual(data.por_mes(filtradas)),
        charts.ventas_por_tienda(data.por_tienda(filtradas)),
        charts.ventas_por_grupo(data.por_grupo(filtradas)),
        charts.productos_mas_vendidos(data.top_productos(filtradas)),
        charts.heatmap_tienda_mes(data.tienda_por_mes(filtradas)),
        charts.estacionalidad(data.estacionalidad(filtradas)),
    ]
    for figura in figuras:
        st.plotly_chart(figura, width="stretch")

    # ------------------------------------------------- tabla desplegable
    with st.expander("Ver datos filtrados (por mes, tienda y categoría)"):
        detalle = data.tabla_detalle(filtradas)
        st.caption(f"{len(detalle):,} filas")
        st.dataframe(
            detalle,
            hide_index=True,
            width="stretch",
            column_config={
                "Unidades": st.column_config.NumberColumn(format="%,d"),
                "Ingresos (₽)": st.column_config.NumberColumn(
                    format="%,d"
                ),
            },
        )
