"""
An energy balance for one EAF heat, per tonne of liquid steel.

Heat in = heat out. The arc supplies what chemistry, hot charge and burners do
not:

    electricity = (steel + slag + FeO reduction + losses
                   - hot charge - oxygen - burners) / electrical efficiency

Every term is in kWh per tonne of liquid steel (kWh/tls), so each one can be
read, printed and argued with on its own. The constants are textbook values,
rounded; the point is to see where the energy goes, not to replace a plant's
own balance.
"""

from dataclasses import dataclass, field

MJ_PER_KWH = 3.6

# Enthalpies relative to 25 C.
H_STEEL_1600 = 1.36        # MJ/kg, liquid low-carbon steel at 1600 C (incl. latent heat ~0.25)
CP_STEEL_LIQ = 0.82e-3     # MJ/(kg K), liquid steel
H_SLAG_1620 = 2.0          # MJ/kg, liquid EAF slag at tapping
H_HOT_METAL_1350 = 1.17    # MJ/kg, blast-furnace hot metal at 1350 C
CP_DRI = 0.65e-3           # MJ/(kg K), solid DRI, mean 25-600 C

# Chemistry.
DH_FEO_C = 152.6 / 72.0    # MJ per kg FeO for FeO + C -> Fe + CO (endothermic)
DH_C_TO_CO = 110.5 / 12.0  # MJ per kg C for C + 1/2 O2 -> CO (exothermic)
O2_PER_KG_C = 11.2 / 12.0  # Nm3 O2 per kg C to CO (the Day 1 number: 0.933)
KWH_PER_NM3_O2 = O2_PER_KG_C ** -1 * DH_C_TO_CO / MJ_PER_KWH   # 2.74 kWh per Nm3
LHV_NG = 35.9              # MJ/Nm3 natural gas


@dataclass
class Charge:
    """The metallic charge and practice of one heat, per tonne of liquid steel."""

    scrap: float = 1.0          # mass fractions of the metallic charge, summing to 1
    dri: float = 0.0
    hot_metal: float = 0.0

    dri_fe_total: float = 0.92  # DRI chemistry
    dri_metallisation: float = 0.92
    dri_carbon: float = 0.02
    dri_gangue: float = 0.045   # SiO2 + Al2O3
    dri_temp_c: float = 25.0    # 600 for hot DRI
    hot_metal_carbon: float = 0.045

    tap_temp_c: float = 1620.0
    basicity: float = 2.0       # CaO / SiO2 in the slag
    base_slag_kg: float = 90.0  # slag of a clean all-scrap heat
    feo_reduced: float = 0.7    # share of DRI FeO reduced back to Fe by carbon

    oxygen_nm3: float = 35.0    # lanced oxygen, beyond what hot metal carbon takes
    burner_ng_nm3: float = 0.0
    burner_efficiency: float = 0.5
    tap_to_tap_min: float = 50.0
    loss_kwh_per_min: float = 1.8   # water-cooled panels, roof, off-gas, per tonne
    electrical_efficiency: float = 0.95

    def __post_init__(self):
        total = self.scrap + self.dri + self.hot_metal
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"charge fractions must sum to 1, got {total:.3f}")


@dataclass
class HeatBalance:
    terms: dict = field(default_factory=dict)   # kWh/tls, + needs heat, - supplies it
    electricity: float = 0.0                    # kWh/tls at the meter
    metallic_t: float = 0.0                     # t of metallic charge per t liquid steel
    slag_kg: float = 0.0

    def table(self):
        rows = [f"{k:<28}{v:>8.0f}" for k, v in self.terms.items()]
        rows.append(f"{'electricity (meter)':<28}{self.electricity:>8.0f}")
        return "\n".join(rows)


def metallic_charge(c: Charge) -> float:
    """Tonnes of metallic charge per tonne of liquid steel (simple Fe yield)."""
    fe_in = c.scrap * 0.985 + c.dri * c.dri_fe_total * (
        c.dri_metallisation + (1 - c.dri_metallisation) * c.feo_reduced) + c.hot_metal * 0.94
    return 0.99 / fe_in


def balance(c: Charge) -> HeatBalance:
    m = metallic_charge(c)
    dri_kg = 1000 * m * c.dri
    hm_kg = 1000 * m * c.hot_metal

    feo_kg = dri_kg * c.dri_fe_total * (1 - c.dri_metallisation) * 72 / 56
    feo_in_slag = feo_kg * (1 - c.feo_reduced)
    gangue_kg = dri_kg * c.dri_gangue
    slag_kg = c.base_slag_kg + gangue_kg * (1 + c.basicity) + feo_in_slag

    h_steel = H_STEEL_1600 + CP_STEEL_LIQ * (c.tap_temp_c - 1600)
    hm_carbon_o2 = hm_kg * c.hot_metal_carbon * O2_PER_KG_C

    t = {
        "liquid steel": 1000 * h_steel / MJ_PER_KWH,
        "slag": slag_kg * H_SLAG_1620 / MJ_PER_KWH,
        "FeO reduction (DRI)": feo_kg * c.feo_reduced * DH_FEO_C / MJ_PER_KWH,
        "losses": c.tap_to_tap_min * c.loss_kwh_per_min,
        "hot metal heat": -hm_kg * H_HOT_METAL_1350 / MJ_PER_KWH,
        "hot DRI heat": -dri_kg * CP_DRI * (c.dri_temp_c - 25) / MJ_PER_KWH,
        "oxygen (C to CO)": -(c.oxygen_nm3 + hm_carbon_o2) * KWH_PER_NM3_O2,
        "burners": -c.burner_ng_nm3 * LHV_NG * c.burner_efficiency / MJ_PER_KWH,
    }
    need = sum(t.values())
    return HeatBalance(terms=t, electricity=need / c.electrical_efficiency,
                       metallic_t=m, slag_kg=slag_kg)


def electricity(**kw) -> float:
    """kWh/tls for a charge given as keyword arguments, e.g. electricity(scrap=0.7, dri=0.3)."""
    return balance(Charge(**kw)).electricity
