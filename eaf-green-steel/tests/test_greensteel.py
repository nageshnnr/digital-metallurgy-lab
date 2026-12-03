"""The model's numbers, checked against physics and against published ranges."""

import pytest

from greensteel import Charge, balance, electricity, intensity, preset_routes, stars, greenness
from greensteel.data import EAF_POWER_RANGES, HOT_METAL_RULE, WORLDSTEEL_2024
from greensteel.eaf import KWH_PER_NM3_O2


def test_oxygen_energy_is_the_day1_number():
    # 0.933 Nm3 O2 burns 1 kg C to CO, releasing 9.21 MJ: 2.74 kWh per Nm3
    assert KWH_PER_NM3_O2 == pytest.approx(2.74, abs=0.01)


def test_liquid_steel_needs_about_380_kwh():
    assert balance(Charge()).terms["liquid steel"] == pytest.approx(382, abs=5)


def test_scrap_heat_in_published_band():
    lo, hi = EAF_POWER_RANGES["intermediate scrap EAFs"]
    assert lo <= electricity() <= hi


def test_cold_dri_heat_in_published_band():
    lo, hi = EAF_POWER_RANGES["worst scrap / >50 % cold DRI"]
    assert lo <= electricity(scrap=0.0, dri=1.0) <= hi


def test_hot_dri_saves_16_to_24_percent():
    cold = electricity(scrap=0.0, dri=1.0)
    hot = electricity(scrap=0.0, dri=1.0, dri_temp_c=600)
    assert 0.16 <= 1 - hot / cold <= 0.24


def test_ten_percent_hot_metal_saves_about_50_kwh():
    saved = electricity() - electricity(scrap=0.9, hot_metal=0.1)
    assert saved == pytest.approx(HOT_METAL_RULE, abs=10)


def test_charge_must_sum_to_one():
    with pytest.raises(ValueError):
        Charge(scrap=0.8, dri=0.3)


def test_route_order_matches_worldsteel():
    r = {x["route"]: x["crude"]["total"] for x in map(intensity, preset_routes())}
    assert r["Scrap EAF"] < r["Gas DRI EAF (80 % DRI)"] < r["Coal DRI EAF (80 % DRI)"]
    assert r["Scrap EAF"] < WORLDSTEEL_2024["DRI-EAF"]


def test_taxonomy_bands():
    assert stars(1.59) == 5 and stars(1.6) == 4 and stars(2.0) == 3 and stars(2.2) == 0
    assert greenness(1.1) == pytest.approx(50)
    assert greenness(3.0) == 0
