# State Machine Definition

## States
- `BOOT`
- `IDLE`
- `MISSION`
- `DEGRADED`
- `SAFE`

---

## State Intent

### BOOT
Initial startup state.

The system begins here and transitions into an operational mode after startup logic is evaluated.

### IDLE
No mission is being executed.

Payload is disabled and the system is waiting for a valid mission command.

### MISSION
Nominal mission execution mode.

Payload is enabled and no confirmed critical condition is active.

### DEGRADED
Mission continues, but the system is operating under degraded conditions.

This state is used for non-critical but important faults such as:
- persistent GPS loss
- low battery

### SAFE
Critical protection mode.

This state is entered when a critical fault condition is detected, such as:
- critical battery
- persistent IMU fault

`SAFE` is latched in the current implementation.

---

## Transition Rules

### BOOT -> IDLE
Condition:
- startup completes
- `mission_cmd == false`
- no critical condition forces immediate escalation

### BOOT -> MISSION
Condition:
- startup completes
- `mission_cmd == true`
- severity is `NONE`

### BOOT -> DEGRADED
Condition:
- startup completes
- `mission_cmd == true`
- severity is `DEGRADED`

### BOOT -> SAFE
Condition:
- startup completes
- severity is `CRITICAL`

---

### IDLE -> IDLE
Condition:
- `mission_cmd == false`

### IDLE -> MISSION
Condition:
- `mission_cmd == true`
- severity is `NONE`

### IDLE -> DEGRADED
Condition:
- `mission_cmd == true`
- severity is `DEGRADED`

### IDLE -> SAFE
Condition:
- severity is `CRITICAL`

---

### MISSION -> MISSION
Condition:
- `mission_cmd == true`
- severity is `NONE`

### MISSION -> DEGRADED
Condition:
- `mission_cmd == true`
- severity is `DEGRADED`

### MISSION -> IDLE
Condition:
- `mission_cmd == false`
- severity is not `CRITICAL`

### MISSION -> SAFE
Condition:
- severity is `CRITICAL`

---

### DEGRADED -> DEGRADED
Condition:
- `mission_cmd == true`
- severity remains `DEGRADED`

### DEGRADED -> MISSION
Condition:
- `mission_cmd == true`
- severity returns to `NONE`

### DEGRADED -> IDLE
Condition:
- `mission_cmd == false`
- severity is not `CRITICAL`

### DEGRADED -> SAFE
Condition:
- severity becomes `CRITICAL`

---

### SAFE -> SAFE
Condition:
- current implementation latches SAFE after critical entry

There is no automatic recovery transition from `SAFE` in the current implementation.

---

## Output Rules

### In BOOT
- `payload_enabled = false`
- `mission_abort = false`

### In IDLE
- `payload_enabled = false`
- `mission_abort = false`

### In MISSION
- `payload_enabled = true`
- `mission_abort = false`

### In DEGRADED
- `payload_enabled = true`
- `mission_abort = false`

### In SAFE
- `payload_enabled = false`
- `mission_abort = true`

---

## Fault Persistence / Debounce Notes

Fault decisions are not based only on single-sample glitches.

The current implementation includes persistence logic for:
- GPS fault confirmation / recovery
- IMU fault confirmation / recovery

This means:
- short glitches should not immediately trigger a mode transition
- confirmed persistent faults can trigger `DEGRADED` or `SAFE`
- recovery may require multiple good samples