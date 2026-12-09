from typing import Annotated

from .currency import CURRENCIES
from .registry import ureg
from .unit import Unit, one_of, per

# By mass or by volume. Not ton, pint's US short ton, nor oz, the avoirdupois ounce: t and ozt (troy) are meant
VOLUME_UNITS = frozenset(map(ureg.Unit, ("t", "lb", "ozt", "bbl", "gal", "Mcf")))

VolumeUnit = Annotated[Unit, one_of(VOLUME_UNITS)]
"""A unit of a commodity traded by mass or volume, e.g. t or bbl"""

VolumePriceUnit = Annotated[
    Unit,
    per(CURRENCIES, VOLUME_UNITS, "Currency per unit of volume, e.g. USD / bbl"),
]
"""A currency per unit of volume traded in, e.g. USD / t or USD / bbl"""
