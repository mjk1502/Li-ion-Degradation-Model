<div align="center">

# 🔋 Li-ion Battery Degradation Model

**Capacity fade modeling of real 18650 lithium-ion cells across temperatures using the NASA Ames PCoE dataset.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Dataset](https://img.shields.io/badge/Data-NASA%20Ames%20PCoE-0B3D91?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Complete-2ea44f?style=for-the-badge)

[Overview](#-overview) • [Results](#-results) • [Plots](#-visual-results) • [Methodology](#-how-it-works) • [Quickstart](#-quickstart)

</div>

---

## 📌 Overview

A clean, interview-ready **2-file Python pipeline** that analyzes how ambient temperature affects lithium-ion battery aging and predicts **80% State-of-Health (SOH) End-of-Life (EOL)** using a physics-inspired Power-Law model.

| Cell ID | Ambient Temp | Role in Study |
| :--- | :---: | :--- |
| **`B0005`** | **24 °C** | Room-temperature baseline |
| **`B0029`** | **43 °C** | Elevated-temperature stress |
| **`B0053`** | **4 °C** | Cold-temperature operation |

### Key Insights

- **🔥 Heat accelerates permanent fade:** At **43 °C (`B0029`)**, the fade rate climbs to **27.62% / 100 cycles** (vs. **20.83%** at 24 °C), cutting predicted 80% SOH life from **~117 cycles** down to **~69 cycles**.
- **❄️ Cold shrinks usable capacity immediately:** At **4 °C (`B0053`)**, peak capacity starts at just **1.154 Ah** (vs. **~1.85 Ah** at 24 °C and 43 °C) due to sluggish lithium-ion kinetics—not wear. Cold cycling also introduces heavy noise, dropping $R^2$ to **0.261**.
- **📈 Regeneration bumps vs. simple modeling:** Real lab data for `B0005` shows capacity recovery spikes after rest/impedance breaks (cycles ~20, 31, 48, 90, 120, and 151), yet the 2-parameter Power-Law fit still achieves **`R² = 0.951`** and **`RMSE = 0.0422 Ah`**.

---

## 📊 Visual Results

| Temperature Comparison | Power-Law Fit vs. Real NASA Data |
| :---: | :---: |
| ![Real NASA Battery Aging: Temperature Comparison](plots/01_temperature_comparison.png) | ![Power-Law Degradation Fit vs. Real NASA Data](plots/02_power_law_fit.png) |

---

## 📋 Results

### 1. Operational KPIs (`data/kpi_summary.csv`)

| Cell | Temp | Initial Peak (Ah) | Final (Ah) | Cycles | Total Fade % | Fade % / 100 cyc | Obs. EOL (80% SOH) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`B0005`** | 24 °C | 1.856 | 1.325 | 168 | 28.62% | **20.83%** | **101** |
| **`B0029`** | 43 °C | 1.845 | 1.612 | 40 | 12.61% | **27.62%** | — *(not reached)* |
| **`B0053`** | 4 °C | **1.154** | 1.010 | 55 | 12.46% | 12.26% | — *(not reached)* |

### 2. Power-Law Model (`data/model_results.csv`)

$$\text{Loss}(N) = a \cdot N^b$$

| Cell | Temp | `a` | `b` | RMSE (Ah) | $R^2$ | Obs. EOL | Pred. EOL (80% SOH) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`B0005`** | 24 °C | 0.001595 | 1.145 | 0.0422 | **0.951** | 101 | **116.9** |
| **`B0029`** | 43 °C | 0.006321 | 0.962 | 0.0243 | **0.853** | — | **68.6** |
| **`B0053`** | 4 °C | 0.015597 | 0.571 | 0.0348 | 0.261 | — | 111.9 |

> **Methodology note:** Baseline capacity ($Q_0$) uses the early peak across the first 5 cycles to avoid Cycle 1 warm-up dips observed in `B0029` and `B0053`. Log-linear fitting uses positive-loss cycles only.

---

## ⚙️ How It Works

1. **`prepare_data.py`** — Reads raw NASA `.mat` files (or Kaggle `metadata.csv`), extracts discharge cycles, computes relative SOH against early peak capacity, exports `data/clean_battery_data.csv`, and prints `data/kpi_summary.csv`.
2. **`degradation_model.py`** — Fits $\text{Loss} = a \cdot N^b$ via log-linear `np.polyfit`, calculates `RMSE`, $R^2$, and predicted 80% SOH EOL, saves `data/model_results.csv`, and generates both plots in `plots/`.

For a plain-English walkthrough of every KPI, equation, and interview Q&A, see [`PROJECT_GUIDE.md`](PROJECT_GUIDE.md).

---

## 📁 Folder Structure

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
