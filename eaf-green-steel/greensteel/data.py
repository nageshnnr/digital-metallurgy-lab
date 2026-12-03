"""
Published reference values used across the series, each with where it comes from.

The model in this package computes its own numbers; the values here are what
those numbers are checked against, or inputs that cannot be derived from first
principles (a grid emission factor, the taxonomy thresholds).
"""

# --- India: Taxonomy of Green Steel, Ministry of Steel, 12 Dec 2024 ------------
# Scope 1 + Scope 2 + limited Scope 3, per tonne of finished steel (tfs).
TAXONOMY_THRESHOLD = 2.2          # tCO2e/tfs, above this: not green
TAXONOMY_FOUR_STAR = 2.0          # 1.6 to 2.0: four star; 2.0 to 2.2: three star
TAXONOMY_FIVE_STAR = 1.6          # below 1.6: five star
TAXONOMY_SOURCE = "Ministry of Steel, Taxonomy of Green Steel (Dec 2024), steel.gov.in/node/680"

# --- India grid -------------------------------------------------------------
# Weighted average emission factor, CEA CO2 Baseline Database v20.0 (FY 2023-24).
INDIA_GRID_EF = 0.727             # tCO2/MWh
INDIA_GRID_SOURCE = "CEA CO2 Baseline Database for the Indian Power Sector, v20.0 (Dec 2024)"

# --- Route benchmarks (crude steel) -----------------------------------------
# worldsteel Sustainability Indicators 2025, CO2 intensity in 2024, tCO2/tcs.
WORLDSTEEL_2024 = {
    "BF-BOF": 2.34,
    "Scrap-EAF": 0.69,
    "DRI-EAF": 1.47,
    "Global": 1.92,
}
WORLDSTEEL_SOURCE = "worldsteel, Sustainability Indicators Report 2025 (2024 data)"

# India, tCO2/tcs.
INDIA_BENCHMARKS = {
    "India average": 2.54,                 # CSE / CEEW, FY 2023-24
    "Coal DRI route (low)": 2.7,           # CEEW, citing Verma et al. 2024
    "Coal DRI route (high)": 3.1,
}
INDIA_SOURCE = "CEEW (2025-26) and CSE (2026) reports on Indian steel emissions"

# Coal-based DRI kiln alone, tCO2 per tonne DRI (CEEW survey of Indian clusters).
COAL_DRI_T_CO2_PER_T_DRI = (1.54, 2.08)

# --- EAF electricity, published ranges, kWh/t liquid steel --------------------
EAF_POWER_RANGES = {
    "best scrap EAFs": (300, 400),
    "intermediate scrap EAFs": (400, 450),
    "worst scrap / >50 % cold DRI": (450, 650),
}
EAF_POWER_SOURCE = "Influence of metallics and EAF type on specific consumptions (industry survey of 190 furnaces)"
HOT_METAL_RULE = 50     # kWh/t saved per 10 % hot metal (Metals 16(6), 594, 2026)
