# Flight Software SIL Project 🚀

Welcome! This repository houses a lightweight Software-in-the-Loop (SIL) test bench, built around a custom flight software supervisor and mode manager.

Instead of focusing on vehicle dynamics, this project dives into the decision-making layer: what should the system do when things go wrong? By feeding simulated scenario data into a C++ state machine core, we use Python scripts to validate behaviors, plot the results, and extract performance metrics.

Ultimately, it's about proving that the flight software makes the right call, whether the skies are clear or sensors are failing.

---

## 🎯 The Scope: What It Is (and Isn't)

**What it does:**
It acts as the brain of a flight system. It processes time-varying inputs—like battery levels, GPS/IMU availability, and mission commands—and dictates the active operating mode: 
`BOOT` ➔ `IDLE` ➔ `MISSION` ➔ `DEGRADED` ➔ `SAFE`

Based on these state transitions, it triggers critical output signals such as `payload_enabled`, `mission_abort`, `low_battery`, or `imu_fault`.

**What it is *not*:**
This isn't a full flight simulator. You won't find 6-DOF dynamics, actuator physics, or GNC control loops here. The scope is deliberately narrow: testing fault-aware, supervisory software logic.

---

## 💡 Why I Built It This Way

Many software projects stop at *"I wrote a state machine."* I wanted to push this further and make the behavior truly testable, repeatable, and easy to inspect. 

That's why this isn't just a C++ demo; it's a complete verification workflow. It’s built around replayable scenario CSVs, automated validation, and clear visual plotting.

---

## ⚙️ Core Logic: State Machine & Faults

### The Flow
The supervisor follows a strict, deterministic flow:
* **Starts** in `BOOT`.
* **Transitions** to `IDLE` or `MISSION` based on command and system health.
* **Downgrades** to `DEGRADED` for non-critical issues (e.g., low battery, persistent GPS loss).
* **Escalates** to `SAFE` for critical failures (e.g., critical battery, dead IMU).

*Note on the `SAFE` state:* Once the system enters `SAFE`, it is latched. This is an intentional design choice—treating `SAFE` as a protective, terminal mode rather than a state the system can silently recover from on its own.

### Severity Model
To keep the logic readable but expressive, faults are mapped to a simple three-tier severity model:
* **NONE:** All systems nominal.
* **DEGRADED:** Minor or recoverable issues.
* **CRITICAL:** Mission-ending failures.

This structure allows the system to represent meaningful escalation behavior without becoming overly complex.

---

## 📂 Repository Structure

```text
FSW-SIL-PROJECT/
├─ configs/                 # Scenario CSV files
├─ cpp/
│  ├─ include/              # C++ headers
│  └─ src/                  # C++ source files
├─ docs/
│  ├─ examples/             # Selected example figures for documentation
│  ├─ architecture.md       # Architecture notes
│  └─ state_diagram.md      # State machine notes
├─ outputs/
│  ├─ figures/              # Generated plots
│  ├─ logs/                 # Generated trace logs
│  └─ metrics/              # Generated metrics CSV
├─ python/
│  ├─ analyze_metrics.py    # Extracts test metrics
│  ├─ plot_logs.py          # Generates visual data
│  ├─ run_all.py            # Main execution script
│  └─ validate_logs.py      # Automated behavior validation
├─ tests/                   # Reserved for future unit/integration tests
├─ .gitignore
├─ CMakeLists.txt
└─ README.md

## 🧪 Test Scenarios & Coverage

We don't just test the happy path. The `configs/` directory contains a suite of baseline and extended CSV scenarios designed to stress-test the supervisor from multiple angles. 

Instead of manually forcing states, the pipeline replays scenarios that cover:
* **Sensor Dropouts:** GPS loss and subsequent recovery.
* **Resource Drain:** Battery degradation from nominal to critical.
* **Signal Noise:** Differentiating between intermittent IMU glitches (ignore) and persistent faults (trigger `SAFE`).
* **Cascading Failures:** Multi-fault escalation and mission cancellations during degraded states.

---

## 🚀 Build & Run

### Prerequisites
* C++17 compiler
* CMake
* Python 3.x (with `pandas` and `matplotlib`)

```bash
# Install Python dependencies
pip install pandas matplotlib

# Run the entire pipeline
python python/run_all.py
What happens under the hood when you run this?
The script acts as an automated test bench. It builds the C++ project, feeds all configuration CSVs into the state machine, evaluates the expected behaviors via Python, and automatically generates logs, plots, and metrics.

📊 Outputs & Verification
This is where the project transitions from a simple FSM demo into a structured verification bench. Without validation, it’s just code executing; with it, it’s a testable architecture.

For every scenario run, the pipeline generates:

Trace Logs (outputs/logs/): Step-by-step records of input signals and supervisor decisions, making it easy to inspect exactly what happened and why.

Data Visualization (outputs/figures/): Auto-generated timelines showing state transitions, battery curves, and fault flag triggers. (Check docs/examples/ for sample plots).

Performance Metrics (outputs/metrics/): Summaries of reaction times and final-state data.

The validation layer actively checks if the state sequences match expectations, ensures recovery behaviors work, and confirms that SAFE mode latches correctly.

🚧 Limitations & Roadmap
While this project establishes a solid verification mindset—combining fault management, replay testing, and trace generation—it is still a compact sandbox.

Current Limitations:

No realistic stochastic sensor noise models.

Lacks formal requirement traceability.

The tests/ directory is currently a placeholder; unit tests are pending.

Future Work:

Real Log Replay: Upgrading from synthetic CSVs to real flight log ingestion.

Transition Tables: Refactoring guard conditions into explicit, formal transition tables.

Advanced Metrics: Implementing richer reaction-time analysis and failure summaries.

For a deeper dive into the logic, check out docs/architecture.md and docs/state_diagram.md.
