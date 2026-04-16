from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "outputs" / "logs"
FIG_DIR = ROOT / "outputs" / "figures"
TRACE_SUFFIX = "_trace"

STATE_TO_INT = {
    "BOOT": 0,
    "IDLE": 1,
    "MISSION": 2,
    "DEGRADED": 3,
    "SAFE": 4,
}

SEVERITY_TO_INT = {
    "NONE": 0,
    "DEGRADED": 1,
    "CRITICAL": 2,
}


def scenario_name_from_log_path(path: Path):
    name = path.stem
    if name.endswith(TRACE_SUFFIX):
        return name[:-len(TRACE_SUFFIX)]
    return name


def first_time_of_state(df: pd.DataFrame, state_name: str):
    rows = df[df["state"] == state_name]
    if rows.empty:
        return None
    return rows.iloc[0]["time"]


def add_transition_lines(df: pd.DataFrame):
    t_deg = first_time_of_state(df, "DEGRADED")
    t_safe = first_time_of_state(df, "SAFE")
    t_mission = first_time_of_state(df, "MISSION")

    if t_mission is not None:
        plt.axvline(t_mission, linestyle=":", linewidth=1, label="enter MISSION")
    if t_deg is not None:
        plt.axvline(t_deg, linestyle="--", linewidth=1, label="enter DEGRADED")
    if t_safe is not None:
        plt.axvline(t_safe, linestyle="-.", linewidth=1, label="enter SAFE")


def plot_state_timeline(df: pd.DataFrame, scenario_name: str):
    y = df["state"].map(STATE_TO_INT)

    plt.figure(figsize=(11, 4.5))
    plt.step(df["time"], y, where="post", linewidth=2)
    plt.yticks([0, 1, 2, 3, 4], ["BOOT", "IDLE", "MISSION", "DEGRADED", "SAFE"])
    add_transition_lines(df)
    plt.xlabel("time")
    plt.ylabel("state")
    plt.title(f"{scenario_name} - State Timeline")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"{scenario_name}_state.png")
    plt.close()


def plot_battery_vs_time(df: pd.DataFrame, scenario_name: str):
    plt.figure(figsize=(11, 4.5))
    plt.plot(df["time"], df["battery_level"], marker="o", linewidth=2)
    plt.axhline(30, linestyle="--", linewidth=1, label="low threshold")
    plt.axhline(15, linestyle="--", linewidth=1, label="critical threshold")
    add_transition_lines(df)
    plt.xlabel("time")
    plt.ylabel("battery_level")
    plt.title(f"{scenario_name} - Battery vs Time")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"{scenario_name}_battery.png")
    plt.close()


def plot_input_flags(df: pd.DataFrame, scenario_name: str):
    plt.figure(figsize=(11, 4.5))
    plt.step(df["time"], df["gps_ok"], where="post", linewidth=2, label="gps_ok")
    plt.step(df["time"], df["imu_ok"], where="post", linewidth=2, label="imu_ok")
    plt.step(df["time"], df["mission_cmd"], where="post", linewidth=2, label="mission_cmd")
    add_transition_lines(df)
    plt.xlabel("time")
    plt.ylabel("flag")
    plt.ylim(-0.1, 1.2)
    plt.title(f"{scenario_name} - Input Flags")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"{scenario_name}_inputs.png")
    plt.close()


def plot_fault_flags(df: pd.DataFrame, scenario_name: str):
    plt.figure(figsize=(11, 4.5))
    plt.step(df["time"], df["low_battery"], where="post", linewidth=2, label="low_battery")
    plt.step(df["time"], df["gps_fault"], where="post", linewidth=2, label="gps_fault")
    plt.step(df["time"], df["imu_fault"], where="post", linewidth=2, label="imu_fault")
    add_transition_lines(df)
    plt.xlabel("time")
    plt.ylabel("flag")
    plt.ylim(-0.1, 1.2)
    plt.title(f"{scenario_name} - Fault Flags")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"{scenario_name}_faults.png")
    plt.close()


def plot_outputs(df: pd.DataFrame, scenario_name: str):
    severity_int = df["severity"].map(SEVERITY_TO_INT)

    plt.figure(figsize=(11, 4.5))
    plt.step(df["time"], df["payload_enabled"], where="post", linewidth=2, label="payload_enabled")
    plt.step(df["time"], df["mission_abort"], where="post", linewidth=2, label="mission_abort")
    plt.step(df["time"], severity_int, where="post", linewidth=2, label="severity (0/1/2)")
    add_transition_lines(df)
    plt.xlabel("time")
    plt.ylabel("output")
    plt.title(f"{scenario_name} - Outputs")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"{scenario_name}_outputs.png")
    plt.close()


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    log_files = sorted(LOG_DIR.glob("*.csv"))
    if not log_files:
        raise SystemExit("[FAIL] no log files found for plotting")

    for path in log_files:
        scenario_name = scenario_name_from_log_path(path)
        df = pd.read_csv(path)

        plot_state_timeline(df, scenario_name)
        plot_battery_vs_time(df, scenario_name)
        plot_input_flags(df, scenario_name)
        plot_fault_flags(df, scenario_name)
        plot_outputs(df, scenario_name)

        print(f"[PLOT] {scenario_name}")


if __name__ == "__main__":
    main()