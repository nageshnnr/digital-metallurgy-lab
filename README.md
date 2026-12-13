# Digital Metallurgy Lab

*Where steelmaking fundamentals meet machine learning.*

I'm Nageswara Rao, a metallurgical engineer with 14+ years in integrated steel plants: blast furnace operations, steelmaking, and rail mill finishing, flash butt welding and NDT. This lab is the code companion to my **Steel × AI** video series: every episode gets a notebook you can run, which works through the metallurgy, the formula behind it, and a small machine-learning model.

The idea is simple. **An ML model in a steel plant is only as good as the metallurgy behind it.** Each notebook starts from the physics and chemistry, then shows where data and ML add value, and where they fail if the fundamentals are ignored.

## Steel × AI notebooks

| Day | Topic | The formula | The ML part |
|---|---|---|---|
| 1 | [Predicting BOF endpoint carbon and temperature](steel-x-ai/day01-bof-endpoint/notebook.ipynb) | Oxygen balance: 0.933 Nm³ O₂ per kg C | Static charge model vs gradient boosting with off-gas data |
| 2 | [Why your BOF throws iron into the slag](steel-x-ai/day02-slag-feo/notebook.ipynb) | [%C] × [%O] ≈ 0.0025 at ≈ 1600 °C | Predicting end-of-blow slag FeO, with partial dependence |
| 3 | [Your blast furnace has a hidden thermometer](steel-x-ai/day03-bf-silicon/notebook.ipynb) | SiO₂ + C → SiO + CO; τ = V / Q | Forecasting hot metal Si 3 h ahead, with and without lagged inputs |
| Special | [How an AI agent works, in plant language](steel-x-ai/special-ai-agent-anatomy/notebook.ipynb) | C + ½O₂ → CO: ≈ 0.933 Nm³ O₂ per kg C | A tiny agent with an oxygen-balance tool, guardrail, memory and an eval suite that catches a silent model update |
| Metallurgy 101 | [Why motor steel carries 3 % silicon](steel-x-ai/m101-silicon-ngo-steel/notebook.ipynb) | Pₑ = π² t² f² B² / (6ρ); Si raises ρ ≈ 10 → 48 µΩ·cm | Eddy loss vs Si, thickness and frequency; ML on synthetic core-loss data rediscovers the physics |
| Metallurgy 101 | [Solar cells: the metallurgy behind solar energy](steel-x-ai/m101-solar-cell-metallurgy/notebook.ipynb) | E = hc/λ with Eg ≈ 1.12 eV; Δε = (α Cu − α Si)·ΔT | Band-gap cut-off, solder-joint mismatch strain and fatigue trend, degradation over 25–30 years |

New notebooks are added as the series continues.

## EAF & green steel

A second series, on the electric arc furnace and what it takes to call steel green, with a small model package underneath it: an energy balance for one heat, a carbon balance by scope, and India's green steel taxonomy. Every number is checked against published plant data. Start at [eaf-green-steel/](eaf-green-steel/).

| # | Episode | The formula | The model or ML part |
|---|---|---|---|
| 1 | [One tonne, five routes: where the CO₂ of steel comes from](eaf-green-steel/ep01-one-tonne-five-routes/notebook.ipynb) | E = (H_steel + H_slag + Q_FeO + Q_loss − Q_O₂ − H_hot) / η | Five routes rated on India's taxonomy; a regression that predicts well and still misjudges oxygen |
| 2 | [Real numbers: what the papers say, and what a meter says](eaf-green-steel/ep02-real-numbers/notebook.ipynb) | E_Scope2 = kWh × grid factor | Twelve published studies against the balance; a year of real 15-minute meter data; a forecast that leaks and one that doesn't |
| ✎ | [Worked numericals: mass and energy balance of one EAF heat](eaf-green-steel/worked-numericals/notebook.ipynb) | Fe, C, O and slag balances; E = Σ heat terms / η | One 70/30 scrap–DRI heat by hand: 1,032 kg charge, 135 kg slag, 488 kWh/t; checked against the model |

## Tools for the shop floor

| Tool | What it does |
|---|---|
| [Incident-to-Competency](incident-to-competency/) | Turns a Hindi-English voice note about a plant incident into a management note, the competency gaps behind it, a micro-module, an MCQ test and a closure tracker, and replays furnace data to find failed ignitions and skipped purges. Code free on request. |

## Run them

Open any notebook on GitHub to read it with its outputs, or run it in your browser with Google Colab, nothing to install:

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nageshnnr/digital-metallurgy-lab/blob/main/eaf-green-steel/ep01-one-tonne-five-routes/notebook.ipynb) EAF Episode 1 · [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nageshnnr/digital-metallurgy-lab/blob/main/eaf-green-steel/ep02-real-numbers/notebook.ipynb) EAF Episode 2 · [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nageshnnr/digital-metallurgy-lab/blob/main/eaf-green-steel/worked-numericals/notebook.ipynb) EAF worked numericals · [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nageshnnr/digital-metallurgy-lab/blob/main/steel-x-ai/day01-bof-endpoint/notebook.ipynb) Steel × AI Day 1

Any other notebook opens the same way: replace `github.com` with `colab.research.google.com/github` in its address. Or locally:

```bash
pip install -r requirements.txt
jupyter notebook steel-x-ai/
```

## About the data

The datasets in `steel-x-ai/` and in EAF Episode 1 are **synthetic**. They are generated inside each notebook from textbook relationships with deliberate noise, for teaching, and do not represent any real plant.

EAF Episode 2 uses **real, openly licensed data**, kept in `eaf-green-steel/data/` with its credits: EAF figures from twelve published studies (POSTED database, Potsdam Institute for Climate Impact Research, CC BY 4.0) and a year of 15-minute meter readings from a Korean steel plant (UCI Machine Learning Repository, CC BY 4.0).

No SAIL or other employer's operating data is used anywhere in this repository. Where published studies are discussed, they are linked.

## Other material

`explorations/` holds earlier experiments: a history of metals used, an animated metal-usage map, and a plot.

## Connect

Comments, corrections and ideas are welcome, especially from people working on AI and data in steel and metals. Open an issue, or comment on the videos.

- LinkedIn: [linkedin.com/in/nageswara-rao-n](https://www.linkedin.com/in/nageswara-rao-n)
- Email: nag2sign@gmail.com
