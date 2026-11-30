from dataclasses import dataclass
import pandas as pd

@dataclass
class SmfCsv:
    isin: str= None
    market: str = None
    product_currency: str = None
    short_name: str = None
    issue_date: str = None
    maturity_date: str = None
    mifid_date: str = None
    mifid_product: str = None
    nominal: str = None
    issuer: str = None
    global_category: str = None
    guaranteed: str = None
    family_supplier: str = None
    subfamily_supplier: str = None
    supplier_type: str = None
    supplier_category: str = None
    market_code: str = None
    product_type_clasification: str = None
    product_description: str = None

    COLUMN_NAMES = {
    "Isin": "isin",
    "MercadoCotizacion": "market",
    "DivisaProducto": "product_currency",
    "NombreCorto": "short_name",
    "FechaEmision": "issue_date",
    "FechaVencimiento": "maturity_date",
    "FechaMifid": "mifid_date",
    "ProductoMifid": "mifid_product",
    "Nominal": "nominal",
    "Gestora_Emisor": "issuer",
    "CategoriaGlobal": "global_category",
    "Garantizado": "guaranteed",
    "FamiliaProveedor": "family_supplier",
    "SubfamiliaProveedor": "subfamily_supplier",
    "TipoProveedor": "supplier_type",
    "CategoriaProveedor": "supplier_category",
    "CodigoMercado": "market_code",
    "TipoProductoClasificacion": "product_type_clasification",
    "DescripcionTipo": "product_description",
    }

    def __init__(self, row: pd.Series):
        for attr, column_name in self.COLUMN_NAMES.items():
            value = row.get(attr, None)
            setattr(self, column_name, None if pd.isna(value) else value)
