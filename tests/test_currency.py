import math

import pytest
from pydantic import TypeAdapter, ValidationError

from pyntdantic import MINOR_CURRENCIES, MINOR_UNIT_CONVENTIONS, Currency, fx, ureg

CURRENCY = TypeAdapter(Currency)


@pytest.mark.parametrize("code", ["EUR", "GBP", "USD", "JPY", "KWD"])
def test_currency(code):
    assert CURRENCY.dump_python(CURRENCY.validate_python(code)) == code


@pytest.mark.parametrize(
    ("text", "minor", "major", "per_major"),
    [
        ("cGBP", "cGBP", "GBP", 100),
        ("GBp", "cGBP", "GBP", 100),  # By market convention
        ("GBX", "cGBP", "GBP", 100),
        ("cEUR", "cEUR", "EUR", 100),
        ("USd", "cUSD", "USD", 100),
        ("ZAc", "cZAR", "ZAR", 100),
        ("ILA", "cILS", "ILS", 100),
        ("mKWD", "mKWD", "KWD", 1000),  # Fils: ISO 4217's exponent for KWD is 3
    ],
)
def test_minor_unit(text, minor, major, per_major):
    # Converted with no rates, as of one currency
    unit = CURRENCY.validate_python(text)
    assert CURRENCY.dump_python(unit) == minor
    assert (per_major * unit).to(major).magnitude == pytest.approx(1)


def test_minor_unit_conventions_are_of_minor_units():
    for code, aliases in MINOR_UNIT_CONVENTIONS.items():
        assert all(ureg.Unit(a) == ureg.Unit(f"c{code}") for a in aliases)
    # Of ISO 4217's currencies with exponent 2 (139) or 3 (7)
    assert len(MINOR_CURRENCIES) == 146


@pytest.mark.parametrize(
    "text",
    [
        "kEUR",
        "mGBP",  # Not GBP's minor unit
        "cKWD",
        "cJPY",  # JPY has no minor unit
        "MWh",
        "EUR/MWh",
    ],
)
def test_not_a_currency(text):
    with pytest.raises(ValidationError, match="is not one of"):
        CURRENCY.validate_python(text)


def test_converts_at_rates_within_fx():
    ttf = 30 * ureg("EUR/MWh")
    with fx({"EUR": 1.10, "GBP": 1.30}):
        # Via USD: 30 * 1.10 / 1.30 GBP/MWh, of which a therm is 0.0293071 MWh
        assert ttf.to("GBp/therm").magnitude == pytest.approx(74.39497)
        assert ttf.to("cGBP/therm").magnitude == pytest.approx(74.39497)
        assert ttf.to("USD/MMBtu").magnitude == pytest.approx(9.671347)
        # No rate
        assert math.isnan(ttf.to("JPY/MWh").magnitude)

    with fx({"EUR": 1.20, "GBP": 1.30}):
        assert ttf.to("GBp/therm").magnitude == pytest.approx(81.15815)


def test_no_rates_outside_fx():
    with fx({"EUR": 1.10, "GBP": 1.30}):
        pass
    assert math.isnan((1 * ureg.EUR).to("GBP").magnitude)
    assert not any(name.startswith("fx-") for name in ureg._contexts)


def test_one_currency_needs_no_rates():
    gbp = (80 * ureg("GBp/therm")).to("GBP/MWh")
    assert gbp.magnitude == pytest.approx(27.29713)


def test_fx_ends_on_error():
    with pytest.raises(RuntimeError), fx({"EUR": 1.10}):
        raise RuntimeError
    assert math.isnan((1 * ureg.EUR).to("USD").magnitude)
