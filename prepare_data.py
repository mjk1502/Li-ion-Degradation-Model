"""
prepare_data.py
---------------
Reads real NASA battery data (3 cells at different temperatures):
  - B0005 (24 C - room temperature)
  - B0029 (43 C - hot)
  - B0053 ( 4 C - cold)

Works with EITHER:
  1) Kaggle CSV:  data/raw/metadata.csv  (from Patrick Fleith's NASA dataset)
  2) Raw .mat:    data/raw/B0005.mat, B0029.mat, B0053.mat

Outputs:
  - data/clean_battery_data.csv   (columns: cell, temp_C, cycle, capacity_Ah, SOH_pct)
  - data/kpi_summary.csv          (simple 3-row KPI table)
"""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
DATA_DIR = ROOT / "data"

# Cells to compare and their test temperatures [deg C]
CELL_TEMPS = {"B0005": 24, "B0029": 43, "B0053": 4}


def load_from_mat_files():
    mat_paths = [RAW_DIR / f"{cell}.mat" for cell in CELL_TEMPS if (RAW_DIR / f"{cell}.mat").exists()]
    if not mat_paths:
        return pd.DataFrame()
    from scipy.io import loadmat

    rows = []
    for path in mat_paths:
        cell = path.stem.upper()
        temp = CELL_TEMPS[cell]
        raw = loadmat(str(path), simplify_cells=False)
        cycles = raw[cell]["cycle"][0, 0][0]
        cyc_num = 0
        for c in cycles:
            if str(c["type"][0]).strip().lower() != "discharge":
                continue
            cap = float(np.asarray(c["data"][0, 0]["Capacity"]).ravel()[0])
            if np.isfinite(cap) and cap > 0:
                cyc_num += 1
                rows.append({"cell": cell, "temp_C": temp, "cycle": cyc_num, "capacity_Ah": cap})
    return pd.DataFrame(rows)


def load_from_metadata_csv():
    meta_path = RAW_DIR / "metadata.csv"
    if not meta_path.exists():
        return pd.DataFrame()

    df = pd.read_csv(meta_path)
    df["battery_id"] = df["battery_id"].astype(str).str.strip().str.upper()
    df["type"] = df["type"].astype(str).str.strip().str.lower()
    df = df[(df["type"] == "discharge") & (df["battery_id"].isin(CELL_TEMPS.keys()))]
    df = df.sort_values([c for c in ["battery_id", "test_id", "uid"] if c in df.columns])

    rows = []
    for cell, group in df.groupby("battery_id"):
        cyc_num = 0
        for cap_raw in group["Capacity"]:
            cap = pd.to_numeric(cap_raw, errors="coerce")
            if pd.notna(cap) and cap > 0:
                cyc_num += 1
                rows.append({
                    "cell": cell,
                    "temp_C": CELL_TEMPS[cell],
                    "cycle": cyc_num,
                    "capacity_Ah": float(cap),
                })
    return pd.DataFrame(rows)


def compute_kpis(df):
    kpi_rows = []
    for cell, g in df.groupby("cell"):
        q0 = g["capacity_Ah"].iloc[:5].max()  # use early peak (ignores warm-up cycle 1 dip)
        q_end = g["capacity_Ah"].iloc[-1]
        slope, _ = np.polyfit(g["cycle"], g["SOH_pct"], 1)  # % SOH change per cycle
        eol_rows = g[g["SOH_pct"] <= 80.0]
        eol_cycle = int(eol_rows["cycle"].iloc[0]) if not eol_rows.empty else np.nan

        kpi_rows.append({
            "cell": cell,
            "temp_C": int(g["temp_C"].iloc[0]),
            "initial_Ah": round(q0, 3),
            "final_Ah": round(q_end, 3),
            "total_cycles": int(g["cycle"].max()),
            "total_fade_pct": round((q0 - q_end) / q0 * 100, 2),
            "fade_pct_per_100cyc": round(-slope * 100, 2),
            "eol_80_cycle": eol_cycle,
        })
    return pd.DataFrame(kpi_rows)


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    df = load_from_mat_files()
    if df.empty:
        df = load_from_metadata_csv()

    if df.empty:
        print(
            "No dataset found in data/raw/.\n"
            "Put EITHER:\n"
            "  - data/raw/metadata.csv (from Kaggle: 'NASA Battery Dataset' by Patrick Fleith)\n"
            "  - OR data/raw/B0005.mat, B0029.mat, B0053.mat\n"
            "and run: python prepare_data.py"
        )
        return

    # Add relative State of Health (% of early peak capacity, handling warm-up cycle 1 dip)
    df["SOH_pct"] = df.groupby("cell")["capacity_Ah"].transform(lambda s: (s / s.iloc[:5].max()) * 100.0)

    clean_path = DATA_DIR / "clean_battery_data.csv"
    df.to_csv(clean_path, index=False)

    kpis = compute_kpis(df)
    kpi_path = DATA_DIR / "kpi_summary.csv"
    kpis.to_csv(kpi_path, index=False)

    print("\n=== Battery Degradation KPIs ===")
    print(kpis.to_string(index=False))
    print(f"\nSaved: {clean_path}")
    print(f"Saved: {kpi_path}")


if __name__ == "__main__":
    main()
