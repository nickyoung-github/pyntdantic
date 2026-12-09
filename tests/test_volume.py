import pytest
from pydantic import TypeAdapter, ValidationError

from pyntdantic import VolumePriceUnit, VolumeUnit, ureg

VOLUME_UNIT = TypeAdapter(VolumeUnit)
VOLUME_PRICE_UNIT = TypeAdapter(VolumePriceUnit)


def test_bbl_is_an_oil_barrel():
    # Not pint's US liquid barrel
    assert (1 * ureg.bbl).to("gal").magnitude == pytest.approx(42)
    assert ureg.Unit("bbl") != ureg.Unit("barrel")


def test_mcf_is_a_thousand_cubic_feet():
    assert (1 * ureg.Mcf).to("ft**3").magnitude == pytest.approx(1e3)


@pytest.mark.parametrize(
    ("text", "canonical"),
    [
        ("t", "metric_ton"),
        ("tonne", "metric_ton"),
        ("lb", "pound"),
        ("ozt", "troy_ounce"),
        ("bbl", "bbl"),
        ("gal", "gallon"),
        ("Mcf", "Mcf"),
    ],
)
def test_volume_unit(text, canonical):
    assert VOLUME_UNIT.dump_python(VOLUME_UNIT.validate_python(text)) == canonical


@pytest.mark.parametrize(
    "text",
    [
        "ton",  # pint's US short ton
        "oz",  # The avoirdupois ounce
        "barrel",  # The US liquid barrel
        "kt",  # A knot
        "MT",  # A megatesla
        "kg",
        "m**3",
    ],
)
def test_not_a_volume_unit(text):
    with pytest.raises(ValidationError, match="is not one of"):
        VOLUME_UNIT.validate_python(text)


@pytest.mark.parametrize(
    ("text", "canonical"),
    [
        ("USD/t", "USD / metric_ton"),  # e.g. coal
        ("USD/bbl", "USD / bbl"),  # Crude oil
        ("USD/gal", "USD / gallon"),  # Gasoline
        ("USD/ozt", "USD / troy_ounce"),  # Gold
        ("USD/lb", "USD / pound"),  # Copper
        ("USD/Mcf", "USD / Mcf"),
    ],
)
def test_volume_price_unit(text, canonical):
    unit = VOLUME_PRICE_UNIT.validate_python(text)
    assert VOLUME_PRICE_UNIT.dump_python(unit) == canonical


@pytest.mark.parametrize("text", ["USD/ton", "USD/oz", "USD/MWh", "bbl/USD", "USD"])
def test_not_a_volume_price_unit(text):
    with pytest.raises(ValidationError, match="is not Currency per unit of volume"):
        VOLUME_PRICE_UNIT.validate_python(text)
