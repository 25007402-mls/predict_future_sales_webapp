"""Genera los datos ligeros de data/ a partir de los CSV de Kaggle.

sales_train.csv pesa unos 95 MB (más de lo que GitHub acepta), así que no
se sube: este script lo resume por mes, tienda y producto y guarda archivos
pequeños para el Dashboard y los formularios de Predicción.

Uso, desde la carpeta raíz de la web app:
    python scripts/generar_datos.py ../Predict_Future_Sales/data/raw

Archivos que crea en data/:
    ventas_mensuales.csv.gz  unidades, ingresos y precio por mes-tienda-
                             producto
    tiendas.csv              ID, nombre (ruso), ciudad (español) y si está
                             en test.csv
    productos.csv.gz         ID, nombre (ruso) y categoría
    categorias.csv           ID, nombre en español y grupo
"""

import sys  # argumentos de la línea de comandos
from pathlib import Path  # rutas de archivos

import pandas as pd  # tablas de datos

# Permite importar core.config al correr el script desde la raíz
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.config import (  # noqa: E402
    CATEGORIAS,
    CATEGORIAS_PATH,
    CIUDADES,
    GRUPOS,
    PRODUCTOS_PATH,
    TIENDAS_DUPLICADAS,
    TIENDAS_PATH,
    VENTAS_PATH,
)

# Umbrales de limpieza del EDA (pipeline_config.yaml del Proyecto #1)
MAX_PRECIO = 100_000  # precio unitario por encima de esto = error
MAX_UNIDADES_DIA = 1_000  # unidades diarias por encima de esto = error

# Tiendas cuya ciudad no sale de la primera palabra del nombre
CIUDAD_POR_TIENDA = {9: "Venta itinerante", 12: "En línea", 55: "En línea"}


def limpiar(ventas: pd.DataFrame) -> pd.DataFrame:
    """Aplica la limpieza del EDA (Proyecto #1).

    Args:
        ventas: Ventas diarias de sales_train.csv.

    Returns:
        Ventas sin tiendas duplicadas, sin valores extremos y con los
        precios menores o iguales a 0 reemplazados.
    """
    ventas = ventas.copy()  # no se modifica la tabla original
    # 1) Unificar tiendas duplicadas
    ventas["shop_id"] = ventas["shop_id"].replace(TIENDAS_DUPLICADAS)
    # 2) Quitar precios y cantidades diarias extremas
    ventas = ventas[
        (ventas["item_price"] <= MAX_PRECIO)
        & (ventas["item_cnt_day"] <= MAX_UNIDADES_DIA)
    ].copy()
    # 3) Precio <= 0: mediana del mismo producto en la misma tienda
    malo = ventas["item_price"] <= 0
    mediana = (
        ventas[~malo].groupby(["shop_id", "item_id"])["item_price"].median()
    )
    claves = zip(ventas.loc[malo, "shop_id"], ventas.loc[malo, "item_id"])
    ventas.loc[malo, "item_price"] = [mediana[k] for k in claves]
    return ventas


def resumir(ventas: pd.DataFrame) -> pd.DataFrame:
    """Suma las ventas diarias por mes, tienda y producto.

    Args:
        ventas: Ventas diarias ya limpias.

    Returns:
        Una fila por mes-tienda-producto con unidades (netas de
        devoluciones), ingresos en rublos y precio promedio.
    """
    ventas = ventas.assign(
        ingresos=ventas["item_price"] * ventas["item_cnt_day"]
    )
    mensual = ventas.groupby(
        ["date_block_num", "shop_id", "item_id"], as_index=False
    ).agg(
        unidades=("item_cnt_day", "sum"),
        ingresos=("ingresos", "sum"),
        precio=("item_price", "mean"),
    )
    # Enteros y redondeo: el archivo queda más liviano
    mensual["ingresos"] = mensual["ingresos"].round(0).astype("int64")
    mensual["precio"] = mensual["precio"].round(2)
    return mensual.astype({"unidades": "int32"})


def tabla_tiendas(tiendas: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    """Tiendas vigentes con su ciudad en español.

    Args:
        tiendas: shops.csv.
        test: test.csv (para saber qué tiendas se predicen).

    Returns:
        shop_id, tienda (nombre en ruso), ciudad y en_test (1 = la tienda
        está en test.csv).
    """
    tiendas = tiendas[~tiendas["shop_id"].isin(TIENDAS_DUPLICADAS)].copy()
    # Primera palabra del nombre, sin el "!" inicial -> ciudad en español
    primera = tiendas["shop_name"].str.strip("!").str.split().str[0]
    tiendas["ciudad"] = primera.map(CIUDADES)
    for tienda, ciudad in CIUDAD_POR_TIENDA.items():
        tiendas.loc[tiendas["shop_id"] == tienda, "ciudad"] = ciudad
    tiendas["en_test"] = tiendas["shop_id"].isin(test["shop_id"]).astype(int)
    tiendas = tiendas.rename(columns={"shop_name": "tienda"})
    return tiendas[["shop_id", "tienda", "ciudad", "en_test"]]


def grupo_de(categoria: str) -> str:
    """Grupo de una categoría según el inicio de su nombre en español."""
    for inicio, grupo in GRUPOS.items():
        if categoria.startswith(inicio):
            return grupo
    raise ValueError(f"Categoría sin grupo: {categoria}")


def main(carpeta_raw: Path) -> None:
    """Lee los CSV de Kaggle y escribe los archivos de data/."""
    ventas = pd.read_csv(carpeta_raw / "sales_train.csv")
    productos = pd.read_csv(carpeta_raw / "items.csv")
    tiendas = pd.read_csv(carpeta_raw / "shops.csv")
    test = pd.read_csv(carpeta_raw / "test.csv")

    mensual = resumir(limpiar(ventas))
    mensual.to_csv(VENTAS_PATH, index=False)

    tabla_tiendas(tiendas, test).to_csv(TIENDAS_PATH, index=False)

    productos = productos.rename(columns={"item_name": "producto"})
    productos[["item_id", "producto", "item_category_id"]].to_csv(
        PRODUCTOS_PATH, index=False
    )

    categorias = pd.DataFrame(
        {"item_category_id": list(CATEGORIAS),
         "categoria": list(CATEGORIAS.values())}
    )
    categorias["grupo"] = categorias["categoria"].map(grupo_de)
    categorias.to_csv(CATEGORIAS_PATH, index=False)

    print(f"Listo: {len(mensual):,} filas de ventas mensuales")


if __name__ == "__main__":
    # Carpeta con los CSV de Kaggle (por defecto, la del proyecto hermano)
    raiz = Path(__file__).resolve().parents[1]
    por_defecto = raiz.parent / "Predict_Future_Sales" / "data" / "raw"
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else por_defecto)
