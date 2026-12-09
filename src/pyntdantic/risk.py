from typing import Annotated

from .currency import CURRENCIES
from .registry import ureg
from .unit import Unit, per

# Dimensionless, so pint converts between them: e.g. USD / bp to USD / percent
BUMPS = frozenset(map(ureg.Unit, ("bp", "pip", "percent")))

RiskUnit = Annotated[
    Unit,
    per(CURRENCIES, BUMPS, "a currency per basis point, pip or percent, e.g. USD / bp"),
]
"""A sensitivity: a currency per bump of its risk factor, e.g. USD / bp for DV01, USD / pip for FX delta or
USD / percent for vega"""
