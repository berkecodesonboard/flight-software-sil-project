# Flight Software SIL Project - Architecture

## Purpose
This project implements a mini Software-in-the-Loop (SIL) environment for a flight software supervisor / mode manager.

The goal is to simulate nominal and fault conditions, replay them into a C++ flight software core, and analyze the resulting mode transitions, fault responses, and output behavior using Python tooling.

This project does **not** simulate full flight dynamics, 6-DOF motion, or a GNC/autopilot controller.  
Instead, it focuses on software-level supervisory logic and fault-aware mode management.

---

## High-Level Architecture

### 1. Scenario/Input Layer
Scenario inputs are defined in `configs/*.csv`.

Each scenario provides time-indexed values for:
- `time`
- `battery_level`
- `gps_ok`
- `imu_ok`
- `mission_cmd`

This makes the system data-driven and allows new test cases to be added without modifying the C++ core.

---

### 2. C++ Core
The C++ layer is responsible for:
- state machine execution
- mode transition logic
- fault persistence / debounce handling
- fault flag generation
- severity evaluation
- output decision generation

Main responsibilities include:
- deciding whether the system should remain in `MISSION`
- entering `DEGRADED` under non-critical fault conditions
- entering `SAFE` under critical fault conditions
- latching `SAFE` after a critical transition

---

### 3. Logging / Trace Layer
For each scenario replay, the executable generates a log file in:

`outputs/logs/*_trace.csv`

Each trace contains both:
- input signals
- state machine outputs

This allows full traceability between scenario inputs and supervisor behavior.

---

### 4. Python Verification Layer
The Python tooling is responsible for:
- running all scenarios
- automated validation of expected behavior
- plotting state / battery / flags / outputs
- computing summary metrics

The main scripts are:

- `run_all.py`  
  Builds the project, runs all scenarios, validates logs, generates plots, and computes metrics.

- `validate_logs.py`  
  Checks expected state sequences and fault-handling behavior.

- `plot_logs.py`  
  Generates plots for:
  - state timeline
  - battery vs time
  - input flags
  - fault flags
  - outputs

- `analyze_metrics.py`  
  Computes scenario-level summary metrics such as:
  - first mission time
  - first degraded time
  - first safe time
  - first fault occurrence
  - recovery time to mission

---

## Current Scope
The current version focuses on supervisor software behavior rather than full vehicle dynamics.

The simulation includes:
- battery level evolution
- GPS availability / dropout
- IMU availability / persistence
- mission command input
- fault escalation behavior
- mode recovery behavior
- safe-mode latching behavior

---

## Current States
- `BOOT`
- `IDLE`
- `MISSION`
- `DEGRADED`
- `SAFE`

---

## Current Inputs
- `time`
- `battery_level`
- `gps_ok`
- `imu_ok`
- `mission_cmd`

---

## Current Outputs
- `state`
- `payload_enabled`
- `mission_abort`
- `low_battery`
- `gps_fault`
- `imu_fault`
- `severity`

---

## Current Severity Model
The supervisor uses a 3-level severity model:

- `NONE`
- `DEGRADED`
- `CRITICAL`

Typical mapping:
- low battery -> `DEGRADED`
- critical battery -> `CRITICAL`
- persistent GPS loss -> `DEGRADED`
- persistent IMU fault -> `CRITICAL`

---

## Design Intent
The purpose of this architecture is to provide a small but structured verification bench for:
- fault-aware mode management
- replay-driven testing
- automated log validation
- visualization of software behavior
- future extension toward more realistic data replay