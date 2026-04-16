Flight Software SIL Project

A data-driven Software-in-the-Loop (SIL) test bench for a flight software supervisor / mode manager.

This project simulates nominal and fault scenarios, replays them into a C++ supervisor core, and uses Python tooling for automated validation, plotting, and metrics extraction.

What This Project Is

This project models the decision layer of a flight software system.

It evaluates time-varying inputs such as:

battery level
GPS availability
IMU availability
mission command

and decides which operational mode the system should be in:

BOOT
IDLE
MISSION
DEGRADED
SAFE

The project also generates output decisions such as:

payload_enabled
mission_abort
low_battery
gps_fault
imu_fault
severity
What This Project Is Not

This project is not:

a full flight dynamics simulator
a 6-DOF vehicle simulator
a GNC/autopilot controller
a hardware-in-the-loop setup

It focuses only on supervisory flight software behavior and fault-aware mode transitions.

Project Goals

The main goals of this project are:

simulate supervisor behavior under nominal and fault scenarios
verify mode transitions automatically
test fault persistence / debounce behavior
visualize state evolution and fault responses
build a small but structured SIL verification pipeline
Current State Machine
States
BOOT
IDLE
MISSION
DEGRADED
SAFE
Key Behaviors
mission starts from IDLE when mission_cmd == true
persistent GPS loss can trigger DEGRADED
low battery can trigger DEGRADED
critical battery can trigger SAFE
persistent IMU fault can trigger SAFE
SAFE is latched in the current implementation
Severity Model

The project uses a 3-level severity model:

NONE
DEGRADED
CRITICAL

Typical mapping:

low battery -> DEGRADED
critical battery -> CRITICAL
persistent GPS loss -> DEGRADED
persistent IMU fault -> CRITICAL
Repository Structure
FSW-SIL-PROJECT/
├─ configs/                 # scenario CSV files
├─ cpp/
│  ├─ include/              # headers
│  └─ src/                  # C++ source files
├─ docs/
│  ├─ examples/             # selected example figures for documentation
│  ├─ architecture.md       # architecture notes
│  └─ state_diagram.md      # state machine notes
├─ outputs/
│  ├─ figures/              # generated plots
│  ├─ logs/                 # generated trace logs
│  └─ metrics/              # generated metrics CSV
├─ python/
│  ├─ analyze_metrics.py
│  ├─ plot_logs.py
│  ├─ run_all.py
│  └─ validate_logs.py
├─ tests/                   # reserved for future tests
├─ .gitignore
├─ CMakeLists.txt
└─ README.md
Scenario Set
Baseline scenarios
battery_low_to_critical.csv
gps_dropout_recover.csv
gps_plus_low_battery.csv
imu_intermittent_glitch.csv
imu_persistent_after_gps_loss.csv
mission_cancel_during_degraded.csv
Extended scenarios
battery_drain_escalation.csv
gps_burst_then_recover.csv
imu_glitch_then_persistent.csv

These scenarios are replayed automatically through the pipeline.

Example Behaviors Covered

The current scenario set demonstrates:

GPS dropout and recovery
low battery to critical battery escalation
intermittent IMU glitches without false alarms
persistent IMU faults causing safe-mode transition
multi-fault escalation behavior
degraded-to-idle transition when mission is canceled
repeated degradation and recovery behavior
Build and Run
Requirements
C++17 compiler
CMake
Python 3.x
Python packages:
pandas
matplotlib
Install Python dependencies
python -m pip install pandas matplotlib
Run the full pipeline
python python/run_all.py

This command will:

build the C++ project
replay all scenarios from configs/
generate trace logs in outputs/logs/
validate expected behavior
generate plots in outputs/figures/
compute summary metrics in outputs/metrics/
Generated Outputs
Logs

For each scenario, the executable writes a trace log:

outputs/logs/<scenario_name>_trace.csv

These trace logs contain both:

input signals
supervisor outputs

This makes the results fully traceable.

Figures

The plotting pipeline generates:

state timeline plots
battery vs time plots
input flag plots
fault flag plots
output plots
Metrics

The metrics pipeline generates:

outputs/metrics/scenario_metrics.csv

This file summarizes per-scenario timing and final-state behavior.

Example Results

Selected example figures are stored in:

docs/examples/battery_drain_escalation_battery.png
docs/examples/battery_drain_escalation_outputs.png
docs/examples/gps_burst_then_recover_state.png
docs/examples/imu_glitch_then_persistent_faults.png
docs/examples/imu_glitch_then_persistent_state.png

These examples illustrate:

battery threshold crossing
repeated degraded/recovery behavior
persistent fault confirmation
safe-mode transition
Validation Strategy

The validation layer checks:

expected state sequences
fault flag behavior
recovery behavior
safe-mode latching
mission cancel handling

This turns the project into a scenario-driven verification bench, not just a visual demo.

Why This Project Matters

This project demonstrates skills relevant to:

embedded software design
state machine implementation
flight software supervision
fault management
replay-based testing
automated verification
trace generation and analysis

It is especially useful as a compact example of flight software verification thinking.

Current Limitations

The current version does not yet include:

realistic sensor noise models
synthetic stochastic scenario generation
real sensor log replay
formal transition tables / requirement traceability
unit tests in the tests/ folder

The tests/ directory is currently reserved for future work.

Future Work

Planned next steps include:

reaction-time analysis improvements
synthetic realistic scenario generation
real log replay support
richer metrics and failure summaries
explicit transition tables / guard conditions
additional automated tests in tests/
Documentation

Additional notes are available in:

docs/architecture.md
docs/state_diagram.md

These documents describe the current architecture and state-machine logic in more detail.