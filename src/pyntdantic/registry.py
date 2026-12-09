"""The unit registry: one for the application, as pint cannot combine units of different registries. It is pint's
application registry, so that units pint unpickles are of it too"""

import logging

import pint

# Currencies are defined by currency
ureg = pint.UnitRegistry()

# Not with pint's M (mega) prefix: in energy markets, M is a thousand and MM a million
# Its aliases parse, but its canonical str is MMBtu
ureg.define("MMBtu = 1e6 * Btu = _ = mmbtu = MMBTU")
ureg.define("MBtu = 1e3 * Btu")
ureg.define("Mcf = 1e3 * ft ** 3")  # Of gas: cf is not defined

# Risk is in currency per bump, e.g. USD / bp. A pip is of an exchange rate quoted to four places, unlike JPY's
ureg.define("pip = 1e-4")

# Redefining pint's: the oil barrel (pint's bbl is the US liquid barrel, 31.5 gallons) and the basis point (pint's
# bp is the typographic point). Deliberate, so pint's warnings of redefinitions are not logged
_pint_log = logging.getLogger("pint.util")
_disabled, _pint_log.disabled = _pint_log.disabled, True
try:
    ureg.define("bbl = oil_barrel")
    ureg.define("basis_point = 1e-4 = bp")
finally:
    _pint_log.disabled = _disabled

pint.set_application_registry(ureg)
