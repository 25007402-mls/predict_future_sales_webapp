"""Configuración de la web app: rutas, URL del API, menú y nombres.

Regla de capas: aquí solo se guardan valores; no se dibuja nada ni se
leen archivos.
"""

import os  # variables de entorno
from pathlib import Path  # rutas que funcionan en cualquier SO

# --------------------------------------------------------------- rutas
# Carpeta raíz del repositorio (un nivel arriba de core/)
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
VENTAS_PATH = DATA_DIR / "ventas_mensuales.csv.gz"  # mes-tienda-producto
TIENDAS_PATH = DATA_DIR / "tiendas.csv"
PRODUCTOS_PATH = DATA_DIR / "productos.csv.gz"
CATEGORIAS_PATH = DATA_DIR / "categorias.csv"

# ----------------------------------------------------------------- API
# Se puede cambiar sin tocar el código con la variable SALES_API_URL
API_URL = os.environ.get("SALES_API_URL", "http://127.0.0.1:8000")
API_TIMEOUT = 15  # segundos de espera antes de avisar que tardó demasiado

# ---------------------------------------------------------- aplicación
APP_TITLE = "Predicción de ventas"
APP_SUBTITLE = "Tiendas de videojuegos, música y películas (2013-2015)"
APP_ICON = "🛒"

# Menú lateral: nombre -> (ícono, frase descriptiva)
MENU = {
    "Dashboard": ("📊", "Analítica de las ventas históricas"),
    "Predicción": (
        "🔮",
        "Estimación con el API, una o varias combinaciones "
        "tienda-producto",
    ),
}

# --------------------------------------------------------- calendario
MES_A_PREDECIR = 34  # date_block_num de noviembre de 2015
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
    "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]


def nombre_mes(mes: int, corto: bool = True) -> str:
    """Nombre del mes consecutivo (0 = enero 2013).

    Args:
        mes: date_block_num.
        corto: True -> "ene 2013"; False -> "enero 2013".

    Returns:
        Texto con el mes y el año.
    """
    nombre = MESES[mes % 12]
    return f"{nombre[:3] if corto else nombre} {2013 + mes // 12}"


# ---------------------------------------------------------- predicción
# Código explícito para "No disponible" en las listas: usar None en
# st.selectbox se confunde con "sin selección". Se envía al API como null.
CODIGO_NA = "NA"
TEXTO_NA = "No disponible (producto nuevo, sin historial)"
MIN_PARES, MAX_PARES = 1, 8  # pares en "Varias combinaciones"
# Formatos de fecha: el API responde el primero; se muestra el segundo
FORMATO_API = "%Y-%m-%d %H:%M:%S"
FORMATO_PANTALLA = "%d/%m/%Y - %H:%M:%S"

# ---------------------------------------------------------- colores
VERDE = "#2E9E4F"  # botón "Predecir"
VERDE_OSCURO = "#23803F"
# Colores de las gráficas según el tema activo (claro u oscuro)
PALETA = {
    "light": {
        "principal": "#1F3A5F",  # azul marino
        "secundario": "#8A9BB0",  # gris azulado
        "escala": ["#F1F4F8", "#8FA9C9", "#1F3A5F"],  # heatmap
        "texto": "#1F2A37",
        "rejilla": "#E3E8EF",
    },
    "dark": {
        "principal": "#7FA7D9",  # azul claro (contrasta con fondo oscuro)
        "secundario": "#9AA7B8",
        "escala": ["#1B2533", "#3E6596", "#A9C6EA"],
        "texto": "#E6EAF0",
        "rejilla": "#2A3646",
    },
}

# ------------------------------------------------- nombres en español
# Limpieza del EDA (Proyecto #1): tiendas duplicadas -> tienda vigente
TIENDAS_DUPLICADAS = {0: 57, 1: 58, 11: 10}

# Ciudad (primera palabra del nombre de la tienda, en ruso) -> español
CIUDADES = {
    "Якутск": "Yakutsk", "Адыгея": "Adiguesia", "Балашиха": "Balashija",
    "Волжский": "Volzhski", "Вологда": "Vólogda", "Воронеж": "Vorónezh",
    "Выездная": "Venta itinerante", "Жуковский": "Zhukovski",
    "Интернет-магазин": "En línea", "Казань": "Kazán",
    "Калуга": "Kaluga", "Коломна": "Kolomna",
    "Красноярск": "Krasnoyarsk", "Курск": "Kursk", "Москва": "Moscú",
    "Мытищи": "Mytishchi", "Н.Новгород": "Nizhni Nóvgorod",
    "Новосибирск": "Novosibirsk", "Омск": "Omsk",
    "РостовНаДону": "Rostov del Don", "СПб": "San Petersburgo",
    "Самара": "Samara", "Сергиев": "Sérguiev Posad", "Сургут": "Surgut",
    "Томск": "Tomsk", "Тюмень": "Tiumén", "Уфа": "Ufá", "Химки": "Jimki",
    "Цифровой": "En línea", "Чехов": "Chéjov", "Ярославль": "Yaroslavl",
}

# Categoría de producto (item_category_id) -> nombre en español
CATEGORIAS = {
    0: "PC - Audífonos", 1: "Accesorios - PS2", 2: "Accesorios - PS3",
    3: "Accesorios - PS4", 4: "Accesorios - PSP",
    5: "Accesorios - PSVita", 6: "Accesorios - XBOX 360",
    7: "Accesorios - XBOX ONE", 8: "Entradas (digital)",
    9: "Envío de mercancía", 10: "Consolas - PS2", 11: "Consolas - PS3",
    12: "Consolas - PS4", 13: "Consolas - PSP", 14: "Consolas - PSVita",
    15: "Consolas - XBOX 360", 16: "Consolas - XBOX ONE",
    17: "Consolas - Otras", 18: "Juegos - PS2", 19: "Juegos - PS3",
    20: "Juegos - PS4", 21: "Juegos - PSP", 22: "Juegos - PSVita",
    23: "Juegos - XBOX 360", 24: "Juegos - XBOX ONE",
    25: "Juegos - Accesorios para juegos",
    26: "Juegos Android - Digital", 27: "Juegos MAC - Digital",
    28: "Juegos PC - Ediciones adicionales",
    29: "Juegos PC - Ediciones de colección",
    30: "Juegos PC - Ediciones estándar", 31: "Juegos PC - Digital",
    32: "Tarjetas de pago (cine, música, juegos)",
    33: "Tarjetas de pago - Live!", 34: "Tarjetas de pago - Live! (digital)",
    35: "Tarjetas de pago - PSN",
    36: "Tarjetas de pago - Windows (digital)",
    37: "Películas - Blu-Ray", 38: "Películas - Blu-Ray 3D",
    39: "Películas - Blu-Ray 4K", 40: "Películas - DVD",
    41: "Películas - De colección",
    42: "Libros - Artbooks y enciclopedias", 43: "Libros - Audiolibros",
    44: "Libros - Audiolibros (digital)", 45: "Libros - Audiolibros 1C",
    46: "Libros - Negocios", 47: "Libros - Cómics y manga",
    48: "Libros - Informática", 49: "Libros - Material didáctico 1C",
    50: "Libros - Postales", 51: "Libros - Divulgación",
    52: "Libros - Guías de viaje", 53: "Libros - Ficción",
    54: "Libros - Digital", 55: "Música - CD de producción local",
    56: "Música - CD de sello discográfico", 57: "Música - MP3",
    58: "Música - Vinilo", 59: "Música - Video musical",
    60: "Música - Ediciones de regalo",
    61: "Regalos - Artículos de marca",
    62: "Regalos - Gadgets, robots y deporte",
    63: "Regalos - Peluches", 64: "Regalos - Juegos de mesa",
    65: "Regalos - Juegos de mesa compactos",
    66: "Regalos - Postales y calcomanías", 67: "Regalos - Didácticos",
    68: "Regalos - Certificados y servicios", 69: "Regalos - Souvenirs",
    70: "Regalos - Souvenirs colgantes",
    71: "Regalos - Bolsas, álbumes y mousepads", 72: "Regalos - Figuras",
    73: "Software - 1C:Empresa 8", 74: "Software - MAC (digital)",
    75: "Software - Hogar y oficina",
    76: "Software - Hogar y oficina (digital)",
    77: "Software - Educativo", 78: "Software - Educativo (digital)",
    79: "Servicios", 80: "Servicios - Entradas",
    81: "Discos vírgenes (paquete)", 82: "Discos vírgenes (unidad)",
    83: "Pilas",
}

# Grupo de categoría (los mismos 13 del Proyecto #2): se asigna según el
# inicio del nombre en español de la categoría
GRUPOS = {
    "PC": "Accesorios", "Accesorios": "Accesorios",
    "Consolas": "Consolas", "Juegos -": "Juegos de consola",
    "Juegos PC": "Juegos de PC", "Juegos Android": "Juegos digitales",
    "Juegos MAC": "Juegos digitales", "Tarjetas": "Tarjetas de pago",
    "Películas": "Películas", "Libros": "Libros", "Música": "Música",
    "Regalos": "Regalos", "Software": "Software",
    "Entradas": "Servicios", "Envío": "Servicios",
    "Servicios": "Servicios", "Discos": "Discos vírgenes y pilas",
    "Pilas": "Discos vírgenes y pilas",
}
