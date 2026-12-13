<div align="center">
  <img src="assets/header.svg" alt="EAF" width="440">
  <br><br>
  <p><em>Green steel, worked out one heat at a time.</em></p>
  <img src="https://img.shields.io/badge/series-EAF%20%26%20green%20steel-3fbf6f?labelColor=20252b" alt="Series: EAF and green steel">
  <img src="https://img.shields.io/badge/episodes-2%20of%2011-3fbf6f?labelColor=20252b" alt="Episodes: 2 of 11">
  <img src="https://img.shields.io/badge/python-3.10%2B-3fbf6f?labelColor=20252b" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/data-published%20%2B%20real%20meter-3fbf6f?labelColor=20252b" alt="Data: published and real meter data">
</div>

---

This is a series on the electric arc furnace and on what it takes to call steel
"green", written from the shop floor and checked with code. Each episode is a
notebook; underneath them sits `greensteel`, a small Python package (about 300
lines) with an energy balance for one EAF heat, a carbon balance by scope, and
India's green steel taxonomy.

I spent 14 years in integrated plants, at the blast furnace, the converter and
the rail mill, where the carbon came with the coke and nobody counted it per
tonne. That is changing. India published its Taxonomy of Green Steel in
December 2024, the EU's CBAM puts a price on the carbon in exported steel from
2026, and most new capacity being discussed is built around an EAF. I started
the series to understand the furnace that sits at the centre of all of it,
term by term, with numbers I can check.

So every model here is small enough to read end to end, and every number it
gives is compared with something a plant or a published survey reports. When
the two disagree, the notebook says so and says why.

> **Status: Episodes 1 and 2 out.** The energy balance lands inside published
> plant ranges for scrap, cold DRI, hot DRI and hot metal charges without being
> fitted to any of them. The carbon model follows the taxonomy's boundary
> (Scope 1, Scope 2 and a limited Scope 3, per tonne of finished steel).
> Episode 1's heats are synthetic; Episode 2 uses only real, openly licensed
> data (twelve published studies, and a year of a steel plant's meter).

## Run

In the browser, no installation: [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nageshnnr/digital-metallurgy-lab/blob/main/eaf-green-steel/ep01-one-tonne-five-routes/notebook.ipynb) Episode 1 · [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nageshnnr/digital-metallurgy-lab/blob/main/eaf-green-steel/ep02-real-numbers/notebook.ipynb) Episode 2 · [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nageshnnr/digital-metallurgy-lab/blob/main/eaf-green-steel/worked-numericals/notebook.ipynb) Worked numericals

On a laptop:

```bash
pip install -r ../requirements.txt
cd eaf-green-steel
python -m pytest tests            # the model checked against published ranges
jupyter notebook ep01-one-tonne-five-routes/notebook.ipynb
```

Or from Python:

```python
from greensteel import Charge, balance, intensity, preset_routes, label

print(balance(Charge(scrap=0.7, dri=0.3)).table())      # kWh/t, term by term
for r in preset_routes():
    t = intensity(r)["finished"]["total"]
    print(f"{r.name:<28} {t:.2f} t CO2/tfs   {label(t)}")
```

## Inside

| Path | What it holds |
|---|---|
| `greensteel/eaf.py` | `Charge` and `balance()`: heat in = heat out for one heat, every term in kWh per tonne of liquid steel |
| `greensteel/carbon.py` | `Route` and `intensity()`: a carbon balance for Scope 1, electricity for Scope 2, bought iron, lime and alloys for Scope 3; crude and finished steel |
| `greensteel/taxonomy.py` | Greenness percentage and star rating, India 2024 |
| `greensteel/data.py` | Every published value the model is checked against, with its source |
| `tests/` | The checks below, as tests |
| `ep01-…/`, `ep02-…/` | One folder per episode, a notebook in each |
| `worked-numericals/` | Mass and energy balance of one heat, worked by hand step by step, with practice problems |
| `data/` | Real datasets used by the episodes, with their sources and licences |
| `scripts/make_header.py` | Draws the furnace at the top of this page |

To follow one heat from the bucket to a star rating:

1. `greensteel/eaf.py`: `metallic_charge()` works out how many tonnes of
   scrap, DRI and hot metal make one tonne of liquid steel, from the iron each
   brings.
2. `balance()` adds what the heat needs (≈ 382 kWh/t to melt and superheat the
   steel, the slag, the FeO left in DRI) and takes away what the charge brings
   (hot metal, hot DRI, and 2.74 kWh for every Nm³ of oxygen burning carbon to
   CO, the 0.933 Nm³/kg C of [Steel × AI Day 1](../steel-x-ai/day01-bof-endpoint/notebook.ipynb)).
   What is left, over the electrical efficiency, is the meter reading.
3. `greensteel/carbon.py`: `intensity()` counts the carbon in (electrodes,
   injected and charged carbon, the carbon in DRI and hot metal) minus the
   carbon left in the steel, and turns it into Scope 1. The kWh from step 2,
   plus oxygen, ladle furnace and caster, times the grid factor, are Scope 2.
4. The iron bought in (a coal kiln's DRI, a gas shaft's DRI, hot metal), lime
   and ferroalloys are Scope 3. Yields carry crude steel to finished steel, and
   the reheating furnace and mill are added on the way.
5. `greensteel/taxonomy.py`: `label()` turns t CO₂ per tonne of finished steel
   into a star rating.

## Checks

The energy balance, unfitted, against what furnaces report:

| Charge | Model, kWh/t | Published |
|---|--:|---|
| All scrap | 449 | 400–450, intermediate scrap EAFs |
| 100 % cold DRI | 599 | 450–650, furnaces on more than 50 % cold DRI |
| 100 % hot DRI at 600 °C | 479, 20 % less | 16–20 % less than cold DRI |
| 90 % scrap, 10 % hot metal | 402, 47 less | about 50 kWh/t less per 10 % hot metal |

Five routes on India's grid (CEA, 0.727 t CO₂/MWh), against published route
averages:

| Route | EAF kWh/t | t CO₂/tcs | t CO₂/tfs | Taxonomy | Published, t CO₂/tcs |
|---|--:|--:|--:|---|---|
| Scrap EAF | 449 | 0.52 | 0.69 | 5 star | 0.69, worldsteel scrap-EAF 2024 (global grids, wider Scope 3) |
| Scrap EAF + 30 % hot metal | 322 | 1.02 | 1.21 | 5 star | |
| Coal DRI EAF, 80 % DRI | 593 | 2.31 | 2.58 | not green | 2.7–3.1, CEEW for India's coal-DRI route |
| Gas DRI EAF, 80 % DRI | 567 | 1.23 | 1.44 | 5 star | 1.47, worldsteel DRI-EAF 2024 |
| H₂ DRI EAF on green power | 567 | 0.21 | 0.29 | 5 star | |

The coal-DRI route comes out below the Indian surveys because the model
assumes pellets in the kiln (1.84 t CO₂ per t DRI) and grid power for the
furnace, where many plants run on domestic coal and captive coal power. Even on
a zero-carbon grid it reaches four stars, not five: most of its carbon is in
the iron before the iron reaches the furnace.

## Episodes

| # | Episode | The formula | The model or ML part |
|---|---|---|---|
| 1 | [One tonne, five routes: where the CO₂ of steel comes from](ep01-one-tonne-five-routes/notebook.ipynb) | E = (H_steel + H_slag + Q_FeO + Q_loss − Q_O₂ − H_hot) / η | Five routes rated on India's taxonomy; a regression that predicts well and still gets oxygen's value wrong by a factor of six |
| 2 | [Real numbers: what the papers say, and what a meter says](ep02-real-numbers/notebook.ipynb) | E_Scope2 = kWh × grid factor | Twelve studies against the balance; a forecast with R² = 1.00 that leaks, and an honest one |
| ✎ | [Worked numericals: mass and energy balance of one heat](worked-numericals/notebook.ipynb) | Fe, C, O and slag balances; E = Σ heat terms / η | Every step by hand, checked against the model; rules of thumb and five practice problems |
| 3 | Inside the arc: a heat's power profile | P = √3 · U · I · cos φ; arc length and radiation | Bore-in, melt, flat bath; when foamy slag shields the walls |
| 4 | Foamy slag | FeO + C → Fe + CO, slag basicity and viscosity | Predicting power-on time from carbon and oxygen injection |
| 5 | Scrap is not one material | Cu and Sn stay in the steel; dilution balance | Choosing a scrap mix for a copper limit at least cost |
| 6 | DRI, HBI and hot DRI | Metallisation, carbon and gangue in the energy balance | The kWh price of one point of metallisation |
| 7 | India's coal DRI | Kiln carbon balance, char and coal quality | What it would take to bring a kiln route under 2.2 |
| 8 | Hydrogen DRI | Fe₂O₃ + 3H₂ → 2Fe + 3H₂O; ≈ 50 kWh per kg H₂ | Electricity for one tonne of steel, end to end |
| 9 | Grid, PPA and hour of the day | Scope 2: location-based and market-based | Scheduling heats against a solar day |
| 10 | CBAM for an exporter | Embedded emissions and the default values | Filling one product's declaration from plant data |
| 11 | A digital twin of one heat | The balance of episodes 1 and 3–6, run per minute | A soft sensor for bath temperature between samples |

Episodes 3 to 11 are planned and will change as I learn.

## Sources

The values the model is checked against are in `greensteel/data.py`:
Ministry of Steel, *Taxonomy of Green Steel* (December 2024); CEA, *CO₂
Baseline Database for the Indian Power Sector* v20.0; worldsteel,
*Sustainability Indicators Report 2025*; CEEW's reports on coal-based DRI in
Indian clusters; an industry survey of 190 EAFs on specific consumption; and
*Metals* 15(1):13 (2025) and 16(6):594 (2026) on EAF electricity.

No plant's operating data is used anywhere in this folder.
