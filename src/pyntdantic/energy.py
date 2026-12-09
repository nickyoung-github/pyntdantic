from typing import Annotated

from .currency import CURRENCIES
from .registry import ureg
from .unit import Unit, one_of, per

ENERGY_UNITS = frozenset(map(ureg.Unit, ("kWh", "MWh", "GWh", "GJ", "therm", "MMBtu")))

EnergyUnit = Annotated[Unit, one_of(ENERGY_UNITS)]
"""A unit of energy traded in, e.g. MWh"""

EnergyPriceUnit = Annotated[
    Unit,
    per(CURRENCIES, ENERGY_UNITS, "Currency per unit of energy, e.g. EUR / MWh"),
]
"""A currency per unit of energy traded in, e.g. EUR / MWh"""

POWER_UNITS = frozenset(map(ureg.Unit, ("kW", "MW", "GW")))

PowerUnit = Annotated[Unit, one_of(POWER_UNITS)]
"""A unit of power, e.g. MW"""

PowerPriceUnit = Annotated[
    Unit, per(CURRENCIES, POWER_UNITS, "Currency per unit of power, e.g. EUR / MW")
]
"""A currency per unit of power, e.g. EUR / MW for capacity"""
