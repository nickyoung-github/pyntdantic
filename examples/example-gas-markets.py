"""Gas markets with their price units, converting prices between them at FX rates"""  # noqa: N999

from pydantic import BaseModel, ConfigDict

from pyntdantic import EnergyPriceUnit, fx


class GasMarketSpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    unit: EnergyPriceUnit


markets = [
    GasMarketSpec(name="TTF", unit="EUR/MWh"),  # pyright: ignore[reportArgumentType]
    GasMarketSpec(name="NBP", unit="GBp/therm"),  # pyright: ignore[reportArgumentType]
    GasMarketSpec(name="HH", unit="USD/MMBtu"),  # pyright: ignore[reportArgumentType]
]

# Persisted as their canonical units, e.g. {"name":"NBP","unit":"cGBP / therm"}
for market in markets:
    print(market.model_dump_json())

ttf, nbp, hh = markets
ttf_price = 84.0 * ttf.unit

# In USD per unit of each currency
with fx({"EUR": 1.10, "GBP": 1.30}):
    for market in (nbp, hh):
        print(
            f"TTF at {ttf_price:~.2f} is {ttf_price.to(market.unit):~.2f} on {market.name}'s terms"
        )
