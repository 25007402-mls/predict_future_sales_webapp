"""Cliente HTTP del API de predicción y manejo de errores.

Regla de capas: aquí solo se llama al API; no se dibuja nada. Cada falla
se convierte en un ErrorAPI con un mensaje claro en español, distinto
según el caso: el API no está corriendo, tardó demasiado o rechazó los
datos (422).
"""

from typing import Any  # tipo genérico para el JSON

import requests  # llamadas HTTP

from core.config import API_TIMEOUT, API_URL


class ErrorAPI(Exception):
    """Falla al llamar al API, con un mensaje listo para mostrar."""


def _detalle_422(respuesta: requests.Response) -> str:
    """Extrae la causa del rechazo del cuerpo de una respuesta 422."""
    try:
        detalle = respuesta.json().get("detail", "")
    except ValueError:  # el cuerpo no es JSON
        return respuesta.text
    if isinstance(detalle, list):  # formato de FastAPI: lista de errores
        return "; ".join(
            f"{'.'.join(str(p) for p in e.get('loc', [])[1:])}: "
            f"{e.get('msg', '')}"
            for e in detalle
        )
    return str(detalle)


def _post(ruta: str, cuerpo: Any) -> Any:
    """Envía un JSON al API y devuelve la respuesta ya convertida.

    Args:
        ruta: Endpoint, p. ej. "predict_one_row".
        cuerpo: Datos con tipos de Python (int, str, None), no numpy.

    Returns:
        El JSON de la respuesta.

    Raises:
        ErrorAPI: Con el motivo en español.
    """
    url = f"{API_URL}/{ruta}"
    try:
        respuesta = requests.post(url, json=cuerpo, timeout=API_TIMEOUT)
    except requests.ConnectionError as error:
        raise ErrorAPI(
            f"No se pudo conectar con el API en {API_URL}. Verifica que "
            "esté corriendo (uvicorn app.main:app --reload)."
        ) from error
    except requests.Timeout as error:
        raise ErrorAPI(
            f"El API tardó demasiado en responder (más de {API_TIMEOUT} "
            "segundos). Intenta de nuevo en un momento."
        ) from error

    if respuesta.status_code == 422:
        raise ErrorAPI(
            "El API rechazó los datos enviados (error 422): "
            f"{_detalle_422(respuesta)}"
        )
    if respuesta.status_code != 200:
        raise ErrorAPI(
            f"El API respondió con un error {respuesta.status_code}: "
            f"{respuesta.text}"
        )
    return respuesta.json()


def predecir_uno(fila: dict) -> dict:
    """Llama a POST /predict_one_row.

    Args:
        fila: {"shop_id", "item_id", "date_block_num"}.

    Returns:
        {"uuid", "item_cnt_month", "timestamp"}.
    """
    return _post("predict_one_row", fila)


def predecir_varios(filas: list[dict]) -> list[dict]:
    """Llama a POST /predict_multiple_rows.

    Args:
        filas: Lista de {"shop_id", "item_id", "date_block_num"}.

    Returns:
        En el mismo orden: {"uuid", "item_cnt_month", "timestamp",
        "error"} por fila.
    """
    return _post("predict_multiple_rows", filas)
