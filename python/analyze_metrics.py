from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "outputs" / "logs"
METRICS_DIR = ROOT / "outputs" / "metrics"
METRICS_PATH = METRICS_DIR / "scenario_metrics.csv"
TRACE_SUFFIX = "_trace"


def scenario_name_from_log_path(path: Path):
    name = path.stem
    if name.endswith(TRACE_SUFFIX):
        return name[:-len(TRACE_SUFFIX)]
    return name


def first_time(df: pd.DataFrame, condition):
    rows = df[condition]
    if rows.empty:
        return None
    return rows.iloc[0]["time"]


def recovery_time_after_degraded(df: pd.DataFrame):
    deg_rows = df[df["state"] == "DEGRADED"]
    if deg_rows.empty:
        return None

    t_deg = deg_rows.iloc[0]["time"]
    later = df[df["time"] > t_deg]

    mission_rows = later[later["state"] == "MISSION"]
    if mission_rows.empty:
        return None

    return mission_rows.iloc[0]["time"] - t_deg


def build_metrics_for_file(path: Path):
    df = pd.read_csv(path)
    scenario_name = scenario_name_from_log_path(path)

    t_first_mission = first_time(df, df["state"] == "MISSION")
    t_first_degraded = first_time(df, df["state"] == "DEGRADED")
    t_first_safe = first_time(df, df["state"] == "SAFE")

    t_first_gps_fault = first_time(df, df["gps_fault"] == 1)
    t_first_imu_fault = first_time(df, df["imu_fault"] == 1)
    t_first_low_battery = first_time(df, df["low_battery"] == 1)

    recovery_time = recovery_time_after_degraded(df)

    ended_in_safe = int(df.iloc[-1]["state"] == "SAFE")
    ended_in_mission = int(df.iloc[-1]["state"] == "MISSION")
    ended_in_idle = int(df.iloc[-1]["state"] == "IDLE")

    return {
        "scenario": scenario_name,
        "final_state": df.iloc[-1]["state"],
        "first_mission_time": t_first_mission,
        "first_degraded_time": t_first_degraded,
        "first_safe_time": t_first_safe,
        "first_gps_fault_time": t_first_gps_fault,
        "first_imu_fault_time": t_first_imu_fault,
        "first_low_battery_time": t_first_low_battery,
        "recovery_time_to_mission": recovery_time,
        "ended_in_safe": ended_in_safe,
        "ended_in_mission": ended_in_mission,
        "ended_in_idle": ended_in_idle,
    }


def main():
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    log_files = sorted(LOG_DIR.glob("*.csv"))
    if not log_files:
        raise SystemExit("[FAIL] no log files found for metrics")

    rows = [build_metrics_for_file(path) for path in log_files]
    df_metrics = pd.DataFrame(rows)
    df_metrics.to_csv(METRICS_PATH, index=False)

    print(f"[METRICS] wrote {METRICS_PATH}")


if __name__ == "__main__":
    main()