from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
BUILD_DIR = ROOT / "build"
CONFIG_DIR = ROOT / "configs"
LOG_DIR = ROOT / "outputs" / "logs"
FIG_DIR = ROOT / "outputs" / "figures"
METRICS_DIR = ROOT / "outputs" / "metrics"


def run(cmd, cwd=ROOT):
    print(">", " ".join(str(x) for x in cmd))
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def ensure_configured():
    cache = BUILD_DIR / "CMakeCache.txt"
    if not cache.exists():
        run(["cmake", "-S", str(ROOT), "-B", str(BUILD_DIR)])


def build_project():
    ensure_configured()
    run(["cmake", "--build", str(BUILD_DIR), "--config", "Debug"])


def find_executable():
    candidates = [
        BUILD_DIR / "Debug" / "fsw_sil_demo.exe",
        BUILD_DIR / "Release" / "fsw_sil_demo.exe",
        BUILD_DIR / "fsw_sil_demo.exe",
        BUILD_DIR / "fsw_sil_demo",
    ]

    for path in candidates:
        if path.exists():
            return path

    raise FileNotFoundError("Could not find built executable: fsw_sil_demo")


def clean_outputs():
    for directory in [LOG_DIR, FIG_DIR, METRICS_DIR]:
        if directory.exists():
            shutil.rmtree(directory)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)


def main():
    clean_outputs()
    build_project()

    exe = find_executable()
    scenario_files = sorted(CONFIG_DIR.glob("*.csv"))

    if not scenario_files:
        raise SystemExit("[FAIL] no scenario CSV files found in configs/")

    for scen in scenario_files:
        run([str(exe), str(scen)])

    run([sys.executable, str(ROOT / "python" / "validate_logs.py")])
    run([sys.executable, str(ROOT / "python" / "plot_logs.py")])
    run([sys.executable, str(ROOT / "python" / "analyze_metrics.py")])

    print("\n[OK] All scenarios executed, validated, plotted, and analyzed.")


if __name__ == "__main__":
    main()