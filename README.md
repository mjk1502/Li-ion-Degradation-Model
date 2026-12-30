# Li-ion Battery Degradation Model (Python)

A clean, interview-ready **2-file Python project** studying **capacity fade in real lithium-ion batteries** across three temperatures using the **NASA Ames PCoE 18650 dataset**:

- **`B0005`** — **24 °C** (room temperature baseline)
- **`B0029`** — **43 °C** (elevated temperature)
- **`B0053`** — **4 °C** (cold temperature)

## Results

### Operational KPIs (`data/kpi_summary.csv`)

| Cell | Temp | Initial Peak (Ah) | Final (Ah) | Cycles | Total Fade % | Fade % / 100 cyc | Obs. EOL (80% SOH) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`B0005`** | 24 °C | 1.856 | 1.325 | 168 | 28.62% | **20.83%** | **101** |
| **`B0029`** | 43 °C | 1.845 | 1.612 | 40 | 12.61% | **27.62%** | — *(not reached)* |
| **`B0053`** | 4 °C | **1.154** | 1.010 | 55 | 12.46% | 12.26% | — *(not reached)* |

### Power-Law Model (`Loss = a · Cycle^b`, `data/model_results.csv`)

| Cell | Temp | `a` | `b` | RMSE (Ah) | $R^2$ | Obs. EOL | Pred. EOL (80% SOH) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`B0005`** | 24 °C | 0.001595 | 1.145 | 0.0422 | **0.951** | 101 | **116.9** |
| **`B0029`** | 43 °C | 0.006321 | 0.962 | 0.0243 | **0.853** | — | **68.6** |
| **`B0053`** | 4 °C | 0.015597 | 0.571 | 0.0348 | 0.261 | — | 111.9 |

*(Note: `Q0` uses the early peak across the first 5 cycles to avoid Cycle 1 warm-up dips observed in `B0029` and `B0053`, and log-linear fitting uses positive-loss cycles only.)*

### Plots

![Real NASA Battery Aging: Temperature Comparison](plots/01_temperature_comparison.png)

![Power-Law Degradation Fit vs. Real NASA Data](plots/02_power_law_fit.png)

## Key Takeaways

1. **Heat accelerates capacity fade:** At **43 °C (`B0029`)**, fade rate rises to **27.6% / 100 cycles** (vs. **20.8%** at 24 °C), cutting predicted 80% SOH life from **~117 cycles** down to **~69 cycles**.
2. **Cold shrinks usable capacity immediately:** At **4 °C (`B0053`)**, peak capacity starts at just **1.154 Ah** (vs. **~1.85 Ah** at 24 °C and 43 °C) because cold slows lithium-ion kinetics—not because the cell is worn out. Cold cycling also introduces heavy noise, dropping $R^2$ to **0.261**.
3. **Real lab data shows regeneration bumps:** `B0005` displays capacity recovery spikes after rest/impedance breaks (around cycles 20, 31, 48, 90, 120, and 151), yet the simple Power-Law equation still achieves **`R² = 0.951`** and **`RMSE = 0.042 Ah`**.

## How It Works

1. **`prepare_data.py`** — Reads real NASA `.mat` files (or Kaggle `metadata.csv`), extracts discharge cycles, computes relative SOH against early peak capacity, saves `data/clean_battery_data.csv`, and prints `data/kpi_summary.csv`.
2. **`degradation_model.py`** — Fits $\text{Loss} = a \cdot N^b$ via log-linear `np.polyfit`, calculates `RMSE`, `R²`, and predicted 80% SOH EOL, saves `data/model_results.csv`, and outputs both plots in `plots/`.

See [`PROJECT_GUIDE.md`](PROJECT_GUIDE.md) for a plain-English walkthrough of every KPI, equation, and interview Q&A.

## Folder Structure

```text
Li-ion-Degradation-Model/
├── requirements.txt
├── prepare_data.py
├── degradation_model.py
├── README.md
├── PROJECT_GUIDE.md
├── data/
│   ├── raw/                  # B0005.mat, B0029.mat, B0053.mat
│   ├── clean_battery_data.csv
│   ├── kpi_summary.csv
│   └── model_results.csv
└── plots/
    ├── 01_temperature_comparison.png
    └── 02_power_law_fit.png
```

## Run It

```bash
pip install -r requirements.txt
python prepare_data.py
python degradation_model.py
```

## Data Source

NASA Ames Prognostics Center of Excellence (PCoE) Li-ion Battery Aging Dataset (`B0005.mat`, `B0029.mat`, `B0053.mat`).
