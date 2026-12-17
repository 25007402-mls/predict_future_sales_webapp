"""Entrada de la web app: configuración de página, menú y vista activa.

Se ejecuta con:  streamlit run app.py      (http://localhost:8501)
"""

import streamlit as st  # framework de la web app

from core.config import APP_ICON, APP_TITLE

# Título de la pestaña del navegador y página a todo el ancho
st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

st.title(f"{APP_ICON} {APP_TITLE}")
st.caption("En construcción: Dashboard y Predicción.")
