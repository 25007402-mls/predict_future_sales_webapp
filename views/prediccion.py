"""Vista Predicción: estimación de ventas con el API.

Dos pestañas:
- Una combinación: formulario con secciones plegables y POST
  /predict_one_row; el resultado sale en un modal.
- Varias combinaciones: matriz (filas = variables, columnas = pares) de 1
  a 8 pares y POST /predict_multiple_rows; resultado en un modal con tabla.

Las variables de entrada del modelo son tienda, producto y mes. Las ventas
pasadas (lags) y el precio NO se piden: el pipeline los calcula con su
historial guardado. Aquí solo se muestran como referencia (decisión
documentada en el README).
"""

import pandas as pd  # tablas de datos
import streamlit as st  # framework de la web app

from components import prediction as comp
from core.config import MAX_PARES, MIN_PARES, TEXTO_NA
from services import data
from services.api import ErrorAPI, predecir_uno, predecir_varios


def _productos(grupo: str) -> pd.Series:
    """item_id -> etiqueta de los productos de un grupo de categoría."""
    return data.productos_del_grupo(grupo).set_index("item_id")["etiqueta"]


def _nombre_producto(producto: int | None) -> str:
    """Etiqueta del producto o el texto de "No disponible"."""
    if producto is None:
        return TEXTO_NA
    return data.cargar_productos().set_index("item_id")["etiqueta"][producto]


# ------------------------------------------------------- una combinación
def _una_combinacion(
    tiendas: pd.DataFrame, grupos: list[str], tipicos: dict
) -> None:
    """Formulario de un par tienda-producto y botón Predecir."""
    with st.expander("**1. Tienda y producto**", expanded=True):
        col1, col2, col3 = st.columns([3, 2, 4])
        with col1:
            tienda = comp.selector_tienda(
                "uno", tiendas, tipicos["tienda"], etiqueta=True
            )
        with col2:
            grupo = comp.selector_grupo(
                "uno", grupos, tipicos["grupo"], etiqueta=True
            )
        with col3:
            producto = comp.selector_producto(
                "uno", grupo, _productos(grupo),
                tipicos["producto_por_grupo"][grupo], etiqueta=True,
            )
    with st.expander("**2. Mes a predecir**", expanded=True):
        mes = comp.selector_mes("uno", etiqueta=True)

    historial = data.historial_par(tienda, producto, mes)
    with st.expander(
        "**3. Historial de ventas** (lo calcula el modelo solo)",
        expanded=True,
    ):
        st.caption(
            "Unidades vendidas del par en los meses que usa el modelo "
            "(1, 2, 3, 6 y 12 meses antes)."
        )
        comp.mostrar_historial(historial)
    with st.expander("**4. Precio** (lo calcula el modelo solo)",
                     expanded=True):
        comp.mostrar_precio(historial)

    if st.button("Predecir", key="predecir", width="stretch"):
        # JSON con tipos de Python: int o None (null)
        fila = {"shop_id": int(tienda), "item_id": producto,
                "date_block_num": int(mes)}
        try:
            with st.spinner("Calculando la predicción..."):
                resultado = predecir_uno(fila)
        except ErrorAPI as error:
            st.error(str(error), icon="🚫")
        else:
            nombre_tienda = tiendas.set_index("shop_id")["etiqueta"][tienda]
            comp.modal_uno(resultado, nombre_tienda,
                           _nombre_producto(producto))


# ---------------------------------------------------- varias combinaciones
def _agregar_par() -> None:
    """Botón +: agrega un par típico al final (máximo 8)."""
    st.session_state["n_pares"] = min(
        st.session_state["n_pares"] + 1, MAX_PARES
    )


def _quitar_par() -> None:
    """Botón -: quita el último par (mínimo 1) y olvida sus valores."""
    n = st.session_state["n_pares"]
    if n <= MIN_PARES:
        return
    prefijo = f"par{n}_"
    for llave in [k for k in st.session_state if k.startswith(prefijo)]:
        del st.session_state[llave]  # el próximo par nuevo será típico
    st.session_state["n_pares"] = n - 1


def _fila(nombre: str, n: int) -> list:
    """Una fila de la matriz: título a la izquierda y una celda por par."""
    columnas = st.columns([1.4] + [2] * n)
    if nombre:  # "****" vacío se dibujaría como una línea horizontal
        columnas[0].markdown(f"**{nombre}**")
    return columnas[1:]


def _varias_combinaciones(
    tiendas: pd.DataFrame, grupos: list[str], tipicos: dict
) -> None:
    """Matriz de pares (columnas) por variables (filas) y botón."""
    st.session_state.setdefault("n_pares", 2)
    n = st.session_state["n_pares"]

    col_mas, col_menos, col_info = st.columns([1, 1, 6])
    col_mas.button("➕ Agregar par", on_click=_agregar_par,
                   disabled=n >= MAX_PARES, width="stretch")
    col_menos.button("➖ Quitar último", on_click=_quitar_par,
                     disabled=n <= MIN_PARES, width="stretch")
    col_info.caption(f"{n} de {MAX_PARES} pares como máximo.")

    pares = [{} for _ in range(n)]  # valores elegidos de cada par
    with st.expander("**1. Tienda y producto**", expanded=True):
        for i, celda in enumerate(_fila("", n)):
            celda.markdown(f"**Par {i + 1}**")
        for i, celda in enumerate(_fila("Tienda", n)):
            with celda:
                pares[i]["tienda"] = comp.selector_tienda(
                    f"par{i + 1}", tiendas, tipicos["tienda"], False
                )
        for i, celda in enumerate(_fila("Categoría", n)):
            with celda:
                pares[i]["grupo"] = comp.selector_grupo(
                    f"par{i + 1}", grupos, tipicos["grupo"], False
                )
        for i, celda in enumerate(_fila("Producto", n)):
            with celda:
                grupo = pares[i]["grupo"]
                pares[i]["producto"] = comp.selector_producto(
                    f"par{i + 1}", grupo, _productos(grupo),
                    tipicos["producto_por_grupo"][grupo], False,
                )
    with st.expander("**2. Mes a predecir**", expanded=True):
        for i, celda in enumerate(_fila("Mes", n)):
            with celda:
                pares[i]["mes"] = comp.selector_mes(f"par{i + 1}", False)

    historiales = [
        data.historial_par(p["tienda"], p["producto"], p["mes"])
        for p in pares
    ]
    with st.expander("**3. Historial de ventas** (lo calcula el modelo "
                     "solo)", expanded=False):
        for mes in historiales[0]["lags"]:
            for celda, h in zip(_fila(f"Par en {mes}", n), historiales):
                celda.write(f"{h['lags'][mes]:,} unidades")
        for celda, h in zip(_fila("Producto, todas las tiendas", n),
                            historiales):
            celda.write(f"{h['ventas_producto']:,} unidades")
    with st.expander("**4. Precio** (lo calcula el modelo solo)",
                     expanded=False):
        for celda, h in zip(_fila("Último precio", n), historiales):
            celda.write(comp.texto_precio(h["precio"]))
        for celda, h in zip(_fila("Desde la primera venta", n),
                            historiales):
            celda.write(comp.texto_lanzamiento(h["meses_desde_lanzamiento"]))

    if st.button(f"Predecir {n} pares", key="predecir_varios",
                 width="stretch"):
        filas = [
            {"shop_id": int(p["tienda"]), "item_id": p["producto"],
             "date_block_num": int(p["mes"])}
            for p in pares
        ]
        try:
            with st.spinner("Calculando las predicciones..."):
                resultados = predecir_varios(filas)
        except ErrorAPI as error:
            st.error(str(error), icon="🚫")
        else:
            nombres = tiendas.set_index("shop_id")["etiqueta"]
            comp.modal_varios(pd.DataFrame({
                "Par": [f"Par {i + 1}" for i in range(n)],
                "Tienda": [nombres[p["tienda"]] for p in pares],
                "Producto": [_nombre_producto(p["producto"]) for p in pares],
                "Predicción (unidades)": [
                    r["item_cnt_month"] for r in resultados
                ],
                "Fecha": [comp.fecha_legible(r["timestamp"])
                          for r in resultados],
                "UUID": [r["uuid"] for r in resultados],
                "Error": [r["error"] or "" for r in resultados],
            }))


# ------------------------------------------------------------------ vista
def render() -> None:
    """Dibuja la vista Predicción con sus dos pestañas."""
    st.title("🔮 Predicción de ventas")
    st.caption(
        "Estima cuántas unidades venderá un producto en una tienda en "
        "noviembre 2015. Necesita el API de predicción corriendo."
    )
    comp.boton_verde_css("predecir", "predecir_varios")

    tiendas = data.tiendas_prediccion()
    grupos = sorted(data.cargar_categorias()["grupo"].unique())
    tipicos = data.valores_tipicos()  # combinación típica inicial

    una, varias = st.tabs(["Una combinación", "Varias combinaciones"])
    with una:
        _una_combinacion(tiendas, grupos, tipicos)
    with varias:
        _varias_combinaciones(tiendas, grupos, tipicos)
