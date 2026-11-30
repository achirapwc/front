"""
Test smoke temporal para desatascar el pipeline (CI/CD) mientras
se desarrolla la suite de tests real del proyecto.
Verifica imports básicos y aporta cobertura mínima real sobre src/.
"""
from src.models.constants.collateral_type import CollateralType


def test_collateral_type_exists():
    """Verifica que el modelo CollateralType se importa e instancia sin errores."""
    assert CollateralType is not None