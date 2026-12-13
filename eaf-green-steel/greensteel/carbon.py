"""
CO2 per tonne of steel for an EAF route, split the way India's green steel
taxonomy counts it: Scope 1 (the plant's own stacks), Scope 2 (bought
electricity) and a limited Scope 3 (the iron units and lime bought in), carried
through rolling to a tonne of finished steel.

Scope 1 comes from a carbon balance: every kilogram of carbon that enters the
furnace and does not stay in the steel leaves as CO2 (3.664 kg per kg C).
"""

from dataclasses import dataclass, replace

from .eaf import Charge, balance
from .data import INDIA_GRID_EF

CO2_PER_C = 44.0 / 12.0
CO2_PER_NM3_NG = 1.96          # kg CO2 per Nm3 natural gas burnt
CO2_PER_GJ_NG = 56.1           # kg CO2 per GJ natural gas


@dataclass
class Route:
    name: str
    charge: Charge
    dri_upstream: float = 0.0       # tCO2 per t DRI made elsewhere (kiln, shaft)
    hot_metal_upstream: float = 1.7 # tCO2 per t hot metal (BF, incl. coke and sinter)
    electrode_kg: float = 1.8       # graphite consumed, kg/tls
    injected_carbon_kg: float = 10.0
    charged_carbon_kg: float = 5.0
    steel_carbon: float = 0.001     # carbon left in the steel
    oxygen_kwh_per_nm3: float = 0.45
    lf_caster_kwh: float = 45.0     # ladle furnace, caster, auxiliaries
    lime_kg: float = 40.0
    lime_co2: float = 0.78          # t CO2 per t lime (calcination + kiln fuel)
    alloys_kg: float = 12.0         # FeMn, SiMn, FeSi added at tapping and in the ladle
    alloys_co2: float = 4.0         # t CO2 per t ferroalloy (assumed; varies 3-6 by grade and power)
    caster_yield: float = 0.97      # liquid steel -> crude steel (cast)
    mill_yield: float = 0.95        # crude -> finished steel
    reheat_gj: float = 1.1          # reheating furnace fuel per t finished
    mill_kwh: float = 110.0         # rolling mill electricity per t finished
    grid_ef: float = INDIA_GRID_EF  # tCO2/MWh for all bought electricity


def intensity(r: Route) -> dict:
    """tCO2 per tonne, by scope, for crude steel (tcs) and finished steel (tfs)."""
    hb = balance(r.charge)
    m = hb.metallic_t
    c = r.charge
    dri_t, hm_t = m * c.dri, m * c.hot_metal

    carbon_in = (r.electrode_kg + r.injected_carbon_kg + r.charged_carbon_kg
                 + 1000 * dri_t * c.dri_carbon + 1000 * hm_t * c.hot_metal_carbon)
    carbon_out = 1000 * r.steel_carbon
    s1 = (max(carbon_in - carbon_out, 0) * CO2_PER_C
          + c.burner_ng_nm3 * CO2_PER_NM3_NG) / 1000
    o2_total = c.oxygen_nm3 + 1000 * hm_t * c.hot_metal_carbon * 11.2 / 12
    kwh = hb.electricity + o2_total * r.oxygen_kwh_per_nm3 + r.lf_caster_kwh
    s2 = kwh / 1000 * r.grid_ef
    s3 = (dri_t * r.dri_upstream + hm_t * r.hot_metal_upstream
          + r.lime_kg / 1000 * r.lime_co2 + r.alloys_kg / 1000 * r.alloys_co2)

    per_tcs = 1 / r.caster_yield                 # liquid steel per t crude steel
    crude = {"scope1": s1 * per_tcs, "scope2": s2 * per_tcs, "scope3": s3 * per_tcs}
    crude["total"] = sum(crude.values())

    per_tfs = 1 / r.mill_yield
    finished = {k: v * per_tfs for k, v in crude.items() if k != "total"}
    finished["scope1"] += r.reheat_gj * CO2_PER_GJ_NG / 1000
    finished["scope2"] += r.mill_kwh / 1000 * r.grid_ef
    finished["total"] = sum(finished.values())
    return {"route": r.name, "kwh_eaf": hb.electricity, "crude": crude, "finished": finished}


def preset_routes(grid_ef: float = INDIA_GRID_EF) -> list:
    """Four EAF routes an Indian plant can run today, plus one it may run tomorrow."""
    return [
        Route("Scrap EAF", Charge(), grid_ef=grid_ef),
        Route("Scrap EAF + 30 % hot metal", Charge(scrap=0.7, hot_metal=0.3, oxygen_nm3=30),
              grid_ef=grid_ef),
        Route("Coal DRI EAF (80 % DRI)", Charge(scrap=0.2, dri=0.8, dri_carbon=0.0015,
              dri_metallisation=0.88), dri_upstream=1.84, injected_carbon_kg=15,
              grid_ef=grid_ef),
        Route("Gas DRI EAF (80 % DRI)", Charge(scrap=0.2, dri=0.8),
              dri_upstream=0.62, grid_ef=grid_ef),
        Route("H2 DRI EAF on green power", Charge(scrap=0.2, dri=0.8, dri_carbon=0.0),
              dri_upstream=0.05, injected_carbon_kg=12, grid_ef=0.03),
    ]


def with_grid(r: Route, grid_ef: float) -> Route:
    return replace(r, grid_ef=grid_ef)
