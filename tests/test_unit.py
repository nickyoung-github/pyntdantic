import pickle
from typing import Annotated

import pint
import pytest
from pydantic import BaseModel, TypeAdapter, ValidationError

from pyntdantic import Unit, one_of, per, ureg

UNIT = TypeAdapter(Unit)


class Priced(BaseModel):
    unit: Unit


@pytest.mark.parametrize(
    ("text", "canonical"),
    [
        ("EUR/MWh", "EUR / megawatt_hour"),
        ("EUR / megawatt_hour", "EUR / megawatt_hour"),
        ("MWh**-1 * EUR", "EUR / megawatt_hour"),
        ("1/MWh*EUR", "EUR / megawatt_hour"),
        ("GBX/therm", "cGBP / therm"),
        ("USD/mmbtu", "USD / MMBtu"),
    ],
)
def test_serialised_canonically(text, canonical):
    unit = UNIT.validate_python(text)
    assert isinstance(unit, pint.Unit)
    assert UNIT.dump_python(unit) == canonical
    assert UNIT.validate_python(canonical) == unit


def test_validates_units_of_the_registry():
    unit = ureg.Unit("MWh")
    assert UNIT.validate_python(unit) is unit
    with pytest.raises(ValidationError, match="Not a unit"):
        UNIT.validate_python(pint.UnitRegistry().Unit("MWh"))
    with pytest.raises(ValidationError, match="Not a unit"):
        UNIT.validate_python(1)


@pytest.mark.parametrize("text", ["eur/MWh", "EUR/MWH", "0.01 GBP/therm"])
def test_invalid_raises_validation_error(text):
    with pytest.raises(ValidationError):
        UNIT.validate_python(text)


def test_model_round_trip():
    priced = Priced(unit="GBp/therm")  # pyright: ignore[reportArgumentType]
    assert priced.model_dump_json() == '{"unit":"cGBP / therm"}'
    assert Priced.model_validate_json(priced.model_dump_json()) == priced
    assert Priced.model_json_schema()["properties"]["unit"]["type"] == "string"


def test_unpickled_units_are_of_the_registry():
    # As pint's application registry
    assert pickle.loads(pickle.dumps(ureg.Unit("MWh")))._REGISTRY is ureg


def test_mbtu_is_a_thousand_btu():
    assert (1 * ureg.MBtu).to("Btu").magnitude == 1e3
    assert (1 * ureg.MMBtu).to("Btu").magnitude == 1e6


def test_one_of():
    adapter = TypeAdapter(
        Annotated[Unit, one_of(frozenset(map(ureg.Unit, ("MWh", "therm"))))]
    )
    assert adapter.validate_python("megawatt_hour") == ureg.Unit("MWh")
    # As named: an equal amount, but not the same unit
    with pytest.raises(ValidationError, match="is not one of megawatt_hour, therm"):
        adapter.validate_python("MW * h")


EUROS_PER_MWH = TypeAdapter(
    Annotated[
        Unit, per({ureg.Unit("EUR")}, {ureg.Unit("MWh")}, "euros per megawatt hour")
    ]
)


@pytest.mark.parametrize("text", ["EUR/MWh", "MWh**-1 * EUR"])
def test_per(text):
    assert EUROS_PER_MWH.validate_python(text) == ureg.Unit("EUR/MWh")


@pytest.mark.parametrize(
    "text", ["EUR/kWh", "MWh/EUR", "EUR", "EUR * GBP / MWh", "EUR/MWh/d"]
)
def test_not_per(text):
    with pytest.raises(ValidationError, match="is not euros per megawatt hour"):
        EUROS_PER_MWH.validate_python(text)
