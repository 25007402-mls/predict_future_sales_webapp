"""Menú lateral: cada sección es una tarjeta con ícono, nombre y frase.

Es un ``st.sidebar.radio`` con estilo de tarjeta (técnica vista en clase):
el CSS solo afecta al radio con ``key="menu"``, al que Streamlit le pone
la clase ``.st-key-menu``.
"""

import streamlit as st  # framework de la web app

from components.estilo import colores, tema_activo
from core.config import APP_ICON, APP_SUBTITLE, APP_TITLE, MENU


def _css() -> str:
    """Estilos del menú con los colores del tema activo."""
    c = colores()
    oscuro = tema_activo() == "dark"
    fondo = "#1B2533" if oscuro else "#FFFFFF"  # tarjeta sin elegir
    borde = "#2A3646" if oscuro else "#D5DEEA"
    return f"""
<style>
section[data-testid="stSidebar"] {{
    width: 340px !important;
    min-width: 340px !important;
}}
.marca {{ font-size: 1.55rem; font-weight: 800; color: {c["principal"]}; }}
.marca-sub {{ font-size: 0.9rem; opacity: 0.75; margin-bottom: 1rem; }}
.st-key-menu [data-testid="stRadioGroup"] {{ gap: 0.6rem; }}
/* Cada opción (nombre + frase) vive en un div: ese div es la tarjeta */
.st-key-menu [data-testid="stRadioGroup"] > div {{
    width: 100%;
    padding: 0.8rem 1rem;
    border: 1px solid {borde};
    border-radius: 12px;
    background: {fondo};
    transition: all 0.15s ease-in-out;
}}
.st-key-menu [data-testid="stRadioGroup"] > div:hover {{
    border-color: {c["principal"]};
    transform: translateX(4px);
}}
.st-key-menu [data-testid="stRadioGroup"] > div[data-selected="true"] {{
    background: {c["principal"]};
    border-color: {c["principal"]};
}}
/* Oculta el círculo del radio: la tarjeta completa es la opción */
.st-key-menu [data-testid="stRadioOption"] > div > div:first-child {{
    display: none;
}}
.st-key-menu [data-testid="stRadioOption"] {{ width: 100%; }}
.st-key-menu [data-testid="stRadioOption"] p {{
    font-size: 1.1rem;
    font-weight: 600;
}}
/* Frase descriptiva alineada con el nombre, dentro de la tarjeta */
.st-key-menu [data-testid="stRadioCaption"] {{
    padding-left: 0;
    margin-left: 0;
}}
.st-key-menu [data-testid="stRadioGroup"] > div[data-selected="true"] p {{
    color: {"#0F1722" if oscuro else "#FFFFFF"};
}}
</style>
"""


def menu_lateral() -> str:
    """Dibuja el menú en la barra lateral.

    Returns:
        El nombre de la sección elegida ("Dashboard" o "Predicción").
    """
    st.sidebar.markdown(_css(), unsafe_allow_html=True)
    st.sidebar.markdown(
        f'<div class="marca">{APP_ICON} {APP_TITLE}</div>'
        f'<div class="marca-sub">{APP_SUBTITLE}</div>',
        unsafe_allow_html=True,
    )
    opciones = list(MENU)
    return st.sidebar.radio(
        "Menú",
        opciones,
        format_func=lambda op: f"{MENU[op][0]}  {op}",  # ícono + nombre
        captions=[MENU[op][1] for op in opciones],  # frase descriptiva
        key="menu",
        label_visibility="collapsed",
        width="stretch",
    )
