import pytest
from pydantic import TypeAdapter, ValidationError

from pyntdantic import EnergyPriceUnit, EnergyUnit, PowerPriceUnit, PowerUnit, ureg

ENERGY_UNIT = TypeAdapter(EnergyUnit)
ENERGY_PRICE_UNIT = TypeAdapter(EnergyPriceUnit)


@pytest.mark.parametrize(
    ("text", "canonical"),
    [
        ("MWh", "megawatt_hour"),
        ("megawatt_hour", "megawatt_hour"),
        ("kWh", "kilowatt_hour"),
        ("GJ", "gigajoule"),
        ("therm", "therm"),
        ("mmbtu", "MMBtu"),
    ],
)
def test_energy_unit(text, canonical):
    assert ENERGY_UNIT.dump_python(ENERGY_UNIT.validate_python(text)) == canonical


@pytest.mark.parametrize("text", ["mWh", "Wh", "MW*h", "MBtu", "J", "EUR/MWh"])
def test_not_an_energy_unit(text):
    with pytest.raises(ValidationError, match="is not one of"):
        ENERGY_UNIT.validate_python(text)


@pytest.mark.parametrize(
    ("text", "canonical"),
    [
        ("EUR/MWh", "EUR / megawatt_hour"),  # TTF
        ("cGBP/therm", "cGBP / therm"),  # NBP
        ("GBp/therm", "cGBP / therm"),
        ("GBX/therm", "cGBP / therm"),
        ("USD/MMBtu", "USD / MMBtu"),  # Henry Hub
        ("USD/mmbtu", "USD / MMBtu"),
        ("CAD/GJ", "CAD / gigajoule"),  # AECO
        ("MWh**-1 * EUR", "EUR / megawatt_hour"),
    ],
)
def test_energy_price_unit(text, canonical):
    unit = ENERGY_PRICE_UNIT.validate_python(text)
    assert ENERGY_PRICE_UNIT.dump_python(unit) == canonical


@pytest.mark.parametrize(
    "text",
    [
        "EUR/mWh",  # Milli, not mega
        "EUR/Wh",
        "kEUR/MWh",
        "mGBP/therm",
        "EUR/(MW*h)",
        "EUR/t",
        "EUR",
        "MWh/EUR",
        "EUR/MWh/d",
    ],
)
def test_not_an_energy_price_unit(text):
    with pytest.raises(ValidationError, match="is not Currency per unit of energy"):
        ENERGY_PRICE_UNIT.validate_python(text)


POWER_UNIT = TypeAdapter(PowerUnit)
POWER_PRICE_UNIT = TypeAdapter(PowerPriceUnit)


@pytest.mark.parametrize("text", ["kW", "MW", "GW", "megawatt"])
def test_power_unit(text):
    assert POWER_UNIT.validate_python(text) == ureg.Unit(text)


@pytest.mark.parametrize("text", ["mW", "W", "MWh", "hp"])
def test_not_a_power_unit(text):
    with pytest.raises(ValidationError, match="is not one of"):
        POWER_UNIT.validate_python(text)


@pytest.mark.parametrize(
    ("text", "canonical"),
    [("EUR/MW", "EUR / megawatt"), ("GBP/kW", "GBP / kilowatt")],
)
def test_power_price_unit(text, canonical):
    unit = POWER_PRICE_UNIT.validate_python(text)
    assert POWER_PRICE_UNIT.dump_python(unit) == canonical


@pytest.mark.parametrize("text", ["EUR/mW", "EUR/MWh", "kEUR/MW", "EUR/MW/h"])
def test_not_a_power_price_unit(text):
    with pytest.raises(ValidationError, match="is not Currency per unit of power"):
        POWER_PRICE_UNIT.validate_python(text)
