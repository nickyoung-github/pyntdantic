import logging

import pytest
from pydantic import TypeAdapter, ValidationError

from pyntdantic import RiskUnit, ureg

RISK_UNIT = TypeAdapter(RiskUnit)


def test_bp_is_a_basis_point():
    # Not pint's typographic point, which remains as point
    assert ureg.Unit("bp") == ureg.Unit("basis_point")
    assert (1 * ureg.bp).to("dimensionless").magnitude == pytest.approx(1e-4)
    assert (1 * ureg.point).dimensionality == ureg.Unit("m").dimensionality
    # Redefined without pint's warnings, which are logged again after
    assert not logging.getLogger("pint.util").disabled


@pytest.mark.parametrize(
    ("text", "canonical"),
    [
        ("USD/bp", "USD / basis_point"),  # DV01
        ("EUR/basis_point", "EUR / basis_point"),
        ("USD/pip", "USD / pip"),  # FX delta
        ("USD/percent", "USD / percent"),  # Vega
        ("USD/%", "USD / percent"),
    ],
)
def test_risk_unit(text, canonical):
    assert RISK_UNIT.dump_python(RISK_UNIT.validate_python(text)) == canonical


@pytest.mark.parametrize(
    "text", ["USD/bps", "USD/point", "USD", "USD/MWh", "bp/USD", "USD/permille"]
)
def test_not_a_risk_unit(text):
    with pytest.raises(ValidationError, match="is not a currency per basis point"):
        RISK_UNIT.validate_python(text)


def test_converts_between_bumps():
    dv01 = 1000 * ureg("USD/bp")
    assert dv01.to("USD/percent").magnitude == pytest.approx(1e5)
