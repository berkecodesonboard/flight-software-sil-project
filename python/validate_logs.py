from pathlib import Path
import csv
import sys


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "outputs" / "logs"
TRACE_SUFFIX = "_trace"


def load_rows(path: Path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def scenario_name_from_log_path(path: Path):
    name = path.stem
    if name.endswith(TRACE_SUFFIX):
        return name[:-len(TRACE_SUFFIX)]
    return name


def states(rows):
    return [r["state"] for r in rows]


def ints(rows, key):
    return [int(r[key]) for r in rows]


def strs(rows, key):
    return [r[key] for r in rows]


def first_index(seq, value):
    for i, x in enumerate(seq):
        if x == value:
            return i
    return None


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def assert_sequence(actual, expected, name):
    assert_true(
        actual == expected,
        f"{name}: expected state sequence {expected}, got {actual}",
    )


def assert_safe_latched(rows, name):
    s = states(rows)
    mission_abort = ints(rows, "mission_abort")
    payload_enabled = ints(rows, "payload_enabled")

    safe_idx = first_index(s, "SAFE")
    assert_true(safe_idx is not None, f"{name}: SAFE never entered")

    for i in range(safe_idx, len(s)):
        assert_true(s[i] == "SAFE", f"{name}: SAFE is not latched at row {i}")
        assert_true(mission_abort[i] == 1, f"{name}: mission_abort must be 1 in SAFE")
        assert_true(payload_enabled[i] == 0, f"{name}: payload_enabled must be 0 in SAFE")


def validate_gps_dropout_recover(rows):
    expected = ["IDLE", "MISSION", "MISSION", "DEGRADED", "DEGRADED", "DEGRADED", "MISSION"]
    assert_sequence(states(rows), expected, "gps_dropout_recover")
    assert_true("SAFE" not in states(rows), "gps_dropout_recover: should not enter SAFE")
    assert_true(1 in ints(rows, "gps_fault"), "gps_dropout_recover: gps_fault should assert")


def validate_battery_low_to_critical(rows):
    expected = ["IDLE", "MISSION", "DEGRADED", "SAFE", "SAFE"]
    assert_sequence(states(rows), expected, "battery_low_to_critical")
    assert_true(1 in ints(rows, "low_battery"), "battery_low_to_critical: low_battery never asserted")
    assert_true("CRITICAL" in strs(rows, "severity"), "battery_low_to_critical: CRITICAL severity missing")
    assert_safe_latched(rows, "battery_low_to_critical")


def validate_imu_intermittent_glitch(rows):
    expected = ["IDLE", "MISSION", "MISSION", "MISSION", "MISSION", "MISSION"]
    assert_sequence(states(rows), expected, "imu_intermittent_glitch")
    assert_true("SAFE" not in states(rows), "imu_intermittent_glitch: should not enter SAFE")
    assert_true("DEGRADED" not in states(rows), "imu_intermittent_glitch: should not enter DEGRADED")
    assert_true(1 not in ints(rows, "imu_fault"), "imu_intermittent_glitch: imu_fault should never confirm")


def validate_gps_plus_low_battery(rows):
    expected = ["IDLE", "MISSION", "MISSION", "DEGRADED", "DEGRADED", "SAFE", "SAFE"]
    assert_sequence(states(rows), expected, "gps_plus_low_battery")
    assert_true(1 in ints(rows, "gps_fault"), "gps_plus_low_battery: gps_fault should assert")
    assert_true(1 in ints(rows, "low_battery"), "gps_plus_low_battery: low_battery should assert")
    assert_safe_latched(rows, "gps_plus_low_battery")


def validate_imu_persistent_after_gps_loss(rows):
    expected = ["IDLE", "MISSION", "MISSION", "DEGRADED", "DEGRADED", "SAFE", "SAFE"]
    assert_sequence(states(rows), expected, "imu_persistent_after_gps_loss")
    assert_true(1 in ints(rows, "gps_fault"), "imu_persistent_after_gps_loss: gps_fault should assert")
    assert_true(1 in ints(rows, "imu_fault"), "imu_persistent_after_gps_loss: imu_fault should assert")
    assert_safe_latched(rows, "imu_persistent_after_gps_loss")


def validate_mission_cancel_during_degraded(rows):
    expected = ["IDLE", "MISSION", "MISSION", "DEGRADED", "IDLE", "IDLE"]
    assert_sequence(states(rows), expected, "mission_cancel_during_degraded")
    assert_true("SAFE" not in states(rows), "mission_cancel_during_degraded: should not enter SAFE")
    deg_idx = first_index(states(rows), "DEGRADED")
    assert_true(deg_idx is not None, "mission_cancel_during_degraded: DEGRADED missing")
    assert_true(
        "IDLE" in states(rows)[deg_idx + 1:],
        "mission_cancel_during_degraded: should return to IDLE after cancel",
    )


def validate_battery_drain_escalation(rows):
    expected = [
        "IDLE",
        "MISSION",
        "MISSION",
        "MISSION",
        "MISSION",
        "DEGRADED",
        "DEGRADED",
        "DEGRADED",
        "MISSION",
        "MISSION",
        "MISSION",
        "DEGRADED",
        "DEGRADED",
        "DEGRADED",
        "SAFE",
        "SAFE",
        "SAFE",
    ]
    assert_sequence(states(rows), expected, "battery_drain_escalation")
    assert_true(1 in ints(rows, "gps_fault"), "battery_drain_escalation: gps_fault should assert")
    assert_true(1 in ints(rows, "low_battery"), "battery_drain_escalation: low_battery should assert")
    assert_true("CRITICAL" in strs(rows, "severity"), "battery_drain_escalation: CRITICAL severity missing")
    assert_safe_latched(rows, "battery_drain_escalation")


def validate_gps_burst_then_recover(rows):
    expected = [
        "IDLE",
        "MISSION",
        "MISSION",
        "MISSION",
        "MISSION",
        "MISSION",
        "DEGRADED",
        "DEGRADED",
        "DEGRADED",
        "MISSION",
        "MISSION",
        "MISSION",
        "DEGRADED",
        "DEGRADED",
        "MISSION",
    ]
    assert_sequence(states(rows), expected, "gps_burst_then_recover")
    assert_true("SAFE" not in states(rows), "gps_burst_then_recover: should not enter SAFE")

    gps_fault = ints(rows, "gps_fault")
    assert_true(1 in gps_fault, "gps_burst_then_recover: gps_fault should assert at least once")

    degraded_count = states(rows).count("DEGRADED")
    assert_true(degraded_count >= 2, "gps_burst_then_recover: should show repeated degraded behavior")


def validate_imu_glitch_then_persistent(rows):
    expected = [
        "IDLE",
        "MISSION",
        "MISSION",
        "MISSION",
        "MISSION",
        "MISSION",
        "MISSION",
        "SAFE",
        "SAFE",
        "SAFE",
        "SAFE",
    ]
    assert_sequence(states(rows), expected, "imu_glitch_then_persistent")
    assert_true(1 in ints(rows, "imu_fault"), "imu_glitch_then_persistent: imu_fault should assert")
    assert_safe_latched(rows, "imu_glitch_then_persistent")


VALIDATORS = {
    "gps_dropout_recover": validate_gps_dropout_recover,
    "battery_low_to_critical": validate_battery_low_to_critical,
    "imu_intermittent_glitch": validate_imu_intermittent_glitch,
    "gps_plus_low_battery": validate_gps_plus_low_battery,
    "imu_persistent_after_gps_loss": validate_imu_persistent_after_gps_loss,
    "mission_cancel_during_degraded": validate_mission_cancel_during_degraded,
    "battery_drain_escalation": validate_battery_drain_escalation,
    "gps_burst_then_recover": validate_gps_burst_then_recover,
    "imu_glitch_then_persistent": validate_imu_glitch_then_persistent,
}


def main():
    if not LOG_DIR.exists():
        print(f"[FAIL] log directory does not exist: {LOG_DIR}")
        sys.exit(1)

    log_files = sorted(LOG_DIR.glob("*.csv"))
    if not log_files:
        print("[FAIL] no log files found")
        sys.exit(1)

    failed = False

    for path in log_files:
        name = scenario_name_from_log_path(path)
        validator = VALIDATORS.get(name)

        if validator is None:
            print(f"[SKIP] {name}: no validator registered")
            continue

        try:
            rows = load_rows(path)
            validator(rows)
            print(f"[PASS] {name}")
        except Exception as e:
            failed = True
            print(f"[FAIL] {name}: {e}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()