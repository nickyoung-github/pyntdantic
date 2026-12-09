from collections.abc import Set as AbstractSet
from typing import Annotated, Any

import pint
from pydantic import AfterValidator, PlainSerializer, PlainValidator, WithJsonSchema

from .registry import ureg


def _unit(value: Any) -> pint.Unit:
    # The registry's own class: not pint.Unit, of any registry
    if isinstance(value, ureg.Unit):
        return value
    if not isinstance(value, str):
        # Not a TypeError, which pydantic would not report as a ValidationError
        raise ValueError(f"Not a unit of pyntdantic's registry: {value!r}")  # noqa: TRY004
    try:
        return ureg.Unit(value)
    except pint.PintError as e:
        # e.g. UndefinedUnitError, an AttributeError, which pydantic would not either
        raise ValueError(str(e)) from e


Unit = Annotated[
    pint.Unit,
    PlainValidator(_unit),
    # Canonical, e.g. "EUR / megawatt_hour" for "EUR/MWh", so that equal units serialise equally
    PlainSerializer(str, return_type=str),
    WithJsonSchema({"type": "string"}),
]
"""A pint Unit, validated from a str, e.g. "EUR/MWh", and serialised as its canonical str"""


def one_of(units: AbstractSet[pint.Unit]) -> AfterValidator:
    """Validates a unit as one of units, as named: e.g. MWh, but not MW * h or 1000 kWh"""

    def validate(unit: pint.Unit) -> pint.Unit:
        if unit not in units:
            raise ValueError(
                f"{unit} is not one of {', '.join(sorted(map(str, units)))}"
            )
        return unit

    return AfterValidator(validate)


def per(
    numerators: AbstractSet[pint.Unit],
    denominators: AbstractSet[pint.Unit],
    description: str,
) -> AfterValidator:
    """Validates a unit as one of numerators per one of denominators, e.g. EUR / MWh. description describes those in
    the error raised otherwise"""

    def validate(unit: pint.Unit) -> pint.Unit:
        # e.g. (("EUR", 1), ("megawatt_hour", -1)), in either order
        parts = (1 * unit).to_tuple()[1]
        by_exponent = {exponent: ureg.Unit(name) for name, exponent in parts}
        if not (
            len(parts) == 2
            and by_exponent.keys() == {1, -1}
            and by_exponent[1] in numerators
            and by_exponent[-1] in denominators
        ):
            raise ValueError(f"{unit} is not {description}")
        return unit

    return AfterValidator(validate)
