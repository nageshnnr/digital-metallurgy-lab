# Data in this folder

Two real, openly licensed datasets, copied unchanged so the notebooks run
offline and in Colab. Please keep the credits below if you reuse them.

| File | What it is | Source and licence |
|---|---|---|
| `posted_electric_arc_furnace.csv` | EAF inputs (electricity, scrap, DRI, oxygen, electrodes, lime) and costs per tonne of liquid steel, as reported by 12 published studies, each row with its page or table | POSTED, Potsdam open-source techno-economic database, Potsdam Institute for Climate Impact Research. File `posted/database/tedfs/Tech/Electric Arc Furnace.csv`, commit `61d2db0` (11 Dec 2026). Data © Philipp C. Verpoort, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [github.com/PhilippVerpoort/posted](https://github.com/PhilippVerpoort/posted) |
| `steel_industry_energy_2018.csv` | One year (2018) of 15-minute electricity readings from a steel plant: kWh, reactive power, power factor, tCO₂ and load type, 35,040 rows | Sathishkumar V E, Shin C., Cho Y. (2021), *Steel Industry Energy Consumption*, UCI Machine Learning Repository, [doi:10.24432/C52G8C](https://doi.org/10.24432/C52G8C), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Data from DAEWOO Steel Co., Gwangyang, South Korea. |

The meter file matches UCI's published size (35,040 rows, 1 Jan to 31 Dec
2018). SHA-256: `22b56aec08df4d0d2a4e18203e86c680b414c7aa46b3bbde5030e9db625f51cb`.

The DAEWOO plant makes coils and plates; it is not an EAF shop. Episode 2 uses
it for what it is: real meter data from a steel plant, to practise Scope 2
accounting and honest forecasting.
