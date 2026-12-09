# pyntdantic: pint units as pydantic types

`pyntdantic` lets pydantic models and dataclasses hold [pint](https://pint.readthedocs.io) units: validated from
strings, serialised as canonical strings, and constrained to those that make sense, e.g. for trading. It
defines the ISO 4217 currencies and their minor units, so that pint can convert units containing
currencies, using a market data context containing FX rates.

```python
from pydantic import BaseModel
from pyntdantic import EnergyPriceUnit, fx


class GasMarketSpec(BaseModel):
    name: str
    unit: EnergyPriceUnit


ttf = GasMarketSpec(name="TTF", unit="EUR/MWh")
nbp = GasMarketSpec(name="NBP", unit="cGBP/therm")
nbp.model_dump_json()  # {"name":"NBP","unit":"cGBP / therm"}

with fx({"EUR": 1.10, "GBP": 1.30}):  # USD per unit of each
    (84 * ttf.unit).to(nbp.unit)  # 208.31 cGBP / therm
```

## The registry
pint cannot combine units of different registries, so `pyntdantic` has one, `ureg`, which it makes pint's
application registry. It adds to pint's definitions:

- The ISO 4217 currencies (from [iso4217](https://pypi.org/project/iso4217)), and their minor units (see
  [Currencies and FX](#currencies-and-fx))
- `MMBtu` (also `mmbtu`, `MMBTU`), a million Btu, and `MBtu`, a thousand: in energy markets, M is a thousand,
  rather than pint's mega prefix. Likewise `Mcf`, a thousand cubic feet (of gas)
- `pip`, 0.0001 (of an exchange rate quoted to four places: not of JPY's)

It redefines, as meant in trading:

- `bbl`, the oil barrel (42 gallons), rather than pint's US liquid barrel (31.5 gallons, still `barrel`)
- `bp`, the basis point (also `basis_point`), rather than pint's typographic point (still `point`)

Beware other abbreviations, which pint defines otherwise: `ton` is the US short ton, `oz` the avoirdupois ounce,
`kt` a knot, `MT` a megatesla and `bps` a baud. The constraints below reject them, as not among their units.

Units are case-sensitive, as in pint: case-insensitive, `mwh` would be a milliwatt hour and `gbp` pence.

## `Unit`
A pint `Unit` of the registry, validated from a string, e.g. `"EUR/MWh"`, and serialised as its canonical string,
`"EUR / megawatt_hour"`, so that equal units serialise equally however written. Invalid units raise pydantic's
`ValidationError`.

Plain dataclasses do not validate their fields when constructed: use a pydantic dataclass or `BaseModel`, so that
a field holds a `Unit`, rather than the string it was given.

## Constraints
`one_of(units)` and `per(numerators, denominators, description)` constrain a `Unit`, as named: `MWh` is a unit of
energy, but `MW * h`, though equal, is not, so that each unit has one serialisation. E.g.

- `Currency`: an ISO 4217 currency, or the minor unit of one, e.g. `cGBP`
- `EnergyUnit`: one of `ENERGY_UNITS`, `kWh`, `MWh`, `GWh`, `GJ`, `therm` and `MMBtu`
- `EnergyPriceUnit`: a currency per one of `ENERGY_UNITS`, e.g. `EUR / MWh`, `cGBP / therm` or `USD / MMBtu`.
  `EUR / mWh` (milli), `kEUR / MWh` and `EUR / t` are not
- `PowerUnit`: one of `POWER_UNITS`, `kW`, `MW` and `GW`
- `PowerPriceUnit`: a currency per one of `POWER_UNITS`, e.g. `EUR / MW` for capacity
- `VolumeUnit`: one of `VOLUME_UNITS`, commodities traded by mass or volume: `t` (tonne), `lb`, `ozt` (troy ounce),
  `bbl`, `gal` and `Mcf`
- `VolumePriceUnit`: a currency per one of `VOLUME_UNITS`, e.g. `USD / t`, `USD / bbl` or `USD / ozt`
- `RiskUnit`: a sensitivity, a currency per one of `BUMPS`, `bp`, `pip` and `percent`: e.g. `USD / bp` (DV01),
  `USD / pip` (FX delta) or `USD / percent` (vega). They are dimensionless, so pint converts between them, e.g.
  `USD / bp` to `USD / percent`, even between those of different risk factors, such as `USD / bp` and `USD / pip`

`per` takes units with exponents 1 and -1, so not e.g. `USD / m ** 3`. Define your own constraints likewise:

```python
from typing import Annotated
from pyntdantic import CURRENCIES, Unit, per, ureg

PerDayPriceUnit = Annotated[
    Unit, per(CURRENCIES, {ureg.Unit("day")}, "a currency per day, e.g. EUR / day")
]
```

## Currencies and FX
Currencies share a dimension, with no rates between them, so converting between them gives `nan`. Within `fx`, a
pint context, they convert at the rates given, in `BASE_CURRENCY` (USD) per unit of each, so cross rates are via USD:

```python
with fx({"EUR": 1.10, "GBP": 1.30}):
    (30 * ureg("EUR/MWh")).to("cGBP/therm")  # 74.39 cGBP / therm
    (30 * ureg("EUR/MWh")).to("USD/MMBtu")  # 9.67 USD / MMBtu
```

Converting within a currency needs no rates, e.g. `cGBP / therm` to `GBP / MWh`.

ISO 4217 has no codes for minor units, only their exponents, so they are named with the SI prefix for theirs:
`cGBP` (pence), `cEUR` or `cUSD` (cents) for exponent 2 and e.g. `mKWD` (fils) for 3. A currency with exponent 0,
e.g. JPY, has none. `MINOR_CURRENCIES` holds them, `MAJOR_CURRENCIES` the ISO 4217 currencies and `CURRENCIES` both.

`MINOR_UNIT_CONVENTIONS` holds the codes of exchanges and data vendors for some, which are aliases of them:

| Minor unit | Conventions | |
|---|---|---|
| `cGBP` | `GBp`, `GBX` | Pence, e.g. on the London Stock Exchange |
| `cILS` | `ILA` | Agorot, on the Tel Aviv Stock Exchange |
| `cUSD` | `USd` | Cents |
| `cZAR` | `ZAc` | Cents, on the Johannesburg Stock Exchange |

Other prefixes, e.g. `kEUR`, or `mGBP` (not GBP's minor unit), are not currencies.

pint's contexts are of the registry, so the rates also apply to other threads converting meanwhile. Where that
matters, multiply by an FX quantity instead, e.g. `(price * 1.17 * ureg("EUR/GBP")).to("EUR/MWh")`.

The therm is pint's, the EC therm (105.5056 MJ), and Btu the ISO Btu (1055.056 J): the UK therm and the
international Btu differ by about one part in ten million.
