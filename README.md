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
| Special | [Your steel plant doesn't need an AI agent](steel-x-ai/special-workflow-not-agent/notebook.ipynb) ([Short](steel-x-ai/special-workflow-not-agent/short.mp4)) | C + ½O₂ → CO and the BOF heat balance | A four-step workflow (heat balance + ML residual + operator approval) evaluated on 300 unseen heats: 69 % → 91 % within ±15 °C |

New notebooks are added as the series continues.

## Run them

Open any notebook on GitHub to read it with its outputs, or run it in Google Colab or locally:

```bash
pip install -r requirements.txt
jupyter notebook steel-x-ai/
```

## About the data

All datasets in `steel-x-ai/` are **synthetic**. They are generated inside each notebook from textbook relationships with deliberate noise, for teaching. They do not represent any real plant, and no company's operating data is used anywhere in this repository. Where published studies are discussed, they are linked.

## Other material

`explorations/` holds earlier experiments: a history of metals used, an animated metal-usage map, and a plot.

## Connect

Comments, corrections and ideas are welcome, especially from people working on AI and data in steel and metals. Open an issue, or comment on the videos.

- LinkedIn: [linkedin.com/in/nageswara-rao-n](https://www.linkedin.com/in/nageswara-rao-n)
- Email: nag2sign@gmail.com
