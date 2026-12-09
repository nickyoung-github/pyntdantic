from collections.abc import Generator, Mapping
from contextlib import contextmanager
from typing import Annotated
from uuid import uuid4

import pint
from iso4217 import Currency as _ISOCurrency

from .registry import ureg
from .unit import Unit, one_of

# Currencies share a dimension, so that fx can convert between them. Outside it, their rates are unknown: converting
# between them gives nan
BASE_CURRENCY = "USD"

# ISO 4217 has no codes for minor units, only their exponents: they are named with the SI prefix for theirs, e.g.
# cGBP (pence) and mKWD (fils). None for others, e.g. CLF's 4
_MINOR_UNIT_PREFIXES = {2: "c", 3: "m"}

# Market conventions for minor units, e.g. of exchanges and data vendors: aliases of them, as e.g. cGBP is named
MINOR_UNIT_CONVENTIONS: Mapping[str, tuple[str, ...]] = {
    "GBP": ("GBp", "GBX"),  # Pence, e.g. on the London Stock Exchange
    "ILS": ("ILA",),  # Agorot, on the Tel Aviv Stock Exchange
    "USD": ("USd",),  # Cents
    "ZAR": ("ZAc",),  # Cents, on the Johannesburg Stock Exchange
}

ureg.define(f"{BASE_CURRENCY} = [currency]")
_minor_units: list[str] = []
for _currency in _ISOCurrency:
    _code, _exponent = _currency.code, _currency.exponent
    if _code != BASE_CURRENCY:
        ureg.define(f"{_code} = nan * {BASE_CURRENCY}")
    if _exponent in _MINOR_UNIT_PREFIXES:
        _minor_units.append(_minor := f"{_MINOR_UNIT_PREFIXES[_exponent]}{_code}")
        _definition = f"{_minor} = {_code} / {10**_exponent}"
        if _aliases := MINOR_UNIT_CONVENTIONS.get(_code):
            _definition += " = _ = " + " = ".join(_aliases)
        ureg.define(_definition)

MAJOR_CURRENCIES = frozenset(ureg.Unit(c.code) for c in _ISOCurrency)
MINOR_CURRENCIES = frozenset(map(ureg.Unit, _minor_units))
CURRENCIES = MAJOR_CURRENCIES | MINOR_CURRENCIES

Currency = Annotated[Unit, one_of(CURRENCIES)]
"""An ISO 4217 currency, or the minor unit of one, e.g. cGBP (or GBp, by market convention)"""


@contextmanager
def fx(rates: Mapping[str, float]) -> Generator[None]:
    """Converts currencies within the block at rates, in BASE_CURRENCY per unit of each, e.g. {"EUR": 1.10}.

    pint's contexts are of the registry, so apply to other threads converting meanwhile too"""
    # Unique: pint caches conversions by context name
    name = f"fx-{uuid4().hex}"
    context = pint.Context(name)
    for code, rate in rates.items():
        context.redefine(f"{code} = {rate!r} * {BASE_CURRENCY}")
    ureg.add_context(context)
    try:
        with ureg.context(name):
            yield
    finally:
        ureg.remove_context(name)
