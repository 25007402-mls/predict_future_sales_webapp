"""Entrada de la web app: configuración de página, menú y vista activa.

Se ejecuta con:  streamlit run app.py      (http://localhost:8501)
"""

import streamlit as st  # framework de la web app

from components.menu import menu_lateral
from core.config import APP_ICON, APP_TITLE
from views import dashboard, prediccion

# Título de la pestaña del navegador y página a todo el ancho
st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

# Cada sección del menú llama a la función render() de su vista
VISTAS = {"Dashboard": dashboard.render, "Predicción": prediccion.render}

seccion = menu_lateral()  # "Dashboard" o "Predicción"
VISTAS[seccion]()
