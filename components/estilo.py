"""Tema activo (claro u oscuro) y colores que dependen de él."""

import streamlit as st  # framework de la web app

from core.config import PALETA


def tema_activo() -> str:
    """Devuelve "light" o "dark" según el tema que eligió la persona.

    Streamlit informa el tema en ``st.context.theme.type``; si no lo sabe
    (p. ej. en pruebas automáticas) se asume el claro.
    """
    tipo = getattr(st.context.theme, "type", None)
    return tipo if tipo in PALETA else "light"


def colores() -> dict[str, str]:
    """Colores de la paleta para el tema activo."""
    return PALETA[tema_activo()]
