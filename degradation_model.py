"""
degradation_model.py
--------------------
Simple Li-ion Battery Degradation Model (Pure Python)

What this script does:
  1) Loads data/clean_battery_data.csv created by prepare_data.py
  2) Plots real capacity fade across temperatures (24 C vs 43 C vs 4 C)
  3) Fits a Power-Law aging model:  Loss = a * (Cycle ^ b)
     using log-linear regression:   log(Loss) = b * log(Cycle) + log(a)
  4) Prints RMSE, R^2, and observed vs. predicted EOL (80% SOH)
  5) Saves 2 clean plots inside plots/ and a summary CSV in data/
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "clean_battery_data.csv"
PLOTS_DIR = ROOT / "plots"
OUT_CSV = ROOT / "data" / "model_results.csv"


def main():
    if not DATA_FILE.exists():
        print(f"Missing {DATA_FILE}. Run 'python prepare_data.py' first.")
        return

    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_FILE)
    cells = list(df["cell"].unique())
    colors = ["tab:blue", "tab:red", "tab:cyan", "tab:green", "tab:purple"]

    # --- Plot 1: Real Capacity Fade Across Temperatures ---
    plt.figure(figsize=(8.2, 4.6))
    for i, cell in enumerate(cells):
        g = df[df["cell"] == cell].sort_values("cycle")
        temp = int(g["temp_C"].iloc[0])
        plt.plot(
            g["cycle"],
            g["SOH_pct"],
            color=colors[i % len(colors)],
            lw=1.9,
            label=f"{cell} ({temp}°C)",
        )

    plt.axhline(80, color="black", ls="--", lw=1.3, label="80% SOH (EOL)")
    plt.grid(True, alpha=0.35)
    plt.xlabel("Discharge Cycle Number")
    plt.ylabel("Relative SOH [% of Initial Peak]")
    plt.title("Real NASA Battery Aging: Temperature Comparison")
    plt.legend(loc="lower left")
    plt.tight_layout()
    plot1 = PLOTS_DIR / "01_temperature_comparison.png"
    plt.savefig(plot1, dpi=200)
    plt.close()

    # --- Plot 2: Power-Law Fit (Loss = a * Cycle^b) & EOL Forecast ---
    fig, axes = plt.subplots(1, len(cells), figsize=(4.2 * len(cells), 3.9), squeeze=False)
    axes = axes[0]
    results = []

    print("\n=== Power-Law Model Results (Loss = a * Cycle^b) ===")
    for i, cell in enumerate(cells):
        g = df[df["cell"] == cell].sort_values("cycle")
        n = g["cycle"].to_numpy(dtype=float)
        q = g["capacity_Ah"].to_numpy(dtype=float)
        q0 = float(np.max(q[:5]))  # early peak avoids warm-up dip on cycle 1
        temp = int(g["temp_C"].iloc[0])

        # Only use cycles where capacity loss is positive (avoids log(0) distortion)
        loss = q0 - q
        mask = (n > 1) & (loss > 1e-3)

        # Fit log(loss) = b * log(cycle) + log(a)
        b, log_a = np.polyfit(np.log(n[mask]), np.log(loss[mask]), 1)
        a = np.exp(log_a)

        # Model prediction
        q_pred = q0 - a * (n ** b)

        # Validation metrics
        rmse_ah = float(np.sqrt(np.mean((q - q_pred) ** 2)))
        ss_tot = np.sum((q - np.mean(q)) ** 2)
        r2 = float(1 - np.sum((q - q_pred) ** 2) / ss_tot) if ss_tot > 0 else np.nan

        # Observed vs. predicted EOL (80% relative SOH = 20% capacity loss)
        eol_rows = g[q <= 0.80 * q0]
        obs_eol = int(eol_rows["cycle"].iloc[0]) if not eol_rows.empty else np.nan
        pred_eol = float((0.20 * q0 / a) ** (1.0 / b))

        results.append({
            "cell": cell,
            "temp_C": temp,
            "a": round(float(a), 6),
            "b": round(float(b), 3),
            "RMSE_Ah": round(rmse_ah, 4),
            "R2": round(r2, 3),
            "obs_EOL_80_cycle": obs_eol,
            "pred_EOL_80_cycle": round(pred_eol, 1),
        })

        ax = axes[i]
        ax.plot(n, q, "ko", ms=3.2, label="Real Data")
        ax.plot(n, q_pred, "r-", lw=1.8, label=f"Fit (b={b:.2f})")
        ax.axhline(0.80 * q0, color="tab:blue", ls="--", lw=1.2, label="80% SOH")
        ax.grid(True, alpha=0.35)
        ax.set_xlabel("Cycle")
        ax.set_ylabel("Capacity [Ah]")
        ax.set_title(f"{cell} ({temp}°C) | RMSE={rmse_ah:.3f} Ah")
        ax.legend(loc="lower left", fontsize=8)

    fig.suptitle("Power-Law Degradation Fit vs. Real NASA Data", fontweight="bold")
    fig.tight_layout()
    plot2 = PLOTS_DIR / "02_power_law_fit.png"
    fig.savefig(plot2, dpi=200)
    plt.close(fig)

    res_df = pd.DataFrame(results)
    res_df.to_csv(OUT_CSV, index=False)
    print(res_df.to_string(index=False))
    print(f"\nSaved: {OUT_CSV}")
    print(f"Saved: {plot1}")
    print(f"Saved: {plot2}")


if __name__ == "__main__":
    main()
