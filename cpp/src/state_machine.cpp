#include "state_machine.hpp"

StateMachine::StateMachine()
{
    reset();
}

void StateMachine::reset()
{
    current_state_ = State::BOOT;
    safe_latched_ = false;

    gps_bad_count_ = 0;
    gps_good_count_ = 0;
    imu_bad_count_ = 0;
    imu_good_count_ = 0;

    gps_confirmed_fault_ = false;
    imu_confirmed_fault_ = false;
}

void StateMachine::updateGpsPersistence(bool gps_ok)
{
    if (gps_ok)
    {
        gps_good_count_++;
        gps_bad_count_ = 0;

        if (gps_good_count_ >= GPS_GOOD_RECOVER_TICKS)
        {
            gps_confirmed_fault_ = false;
        }
    }
    else
    {
        gps_bad_count_++;
        gps_good_count_ = 0;

        if (gps_bad_count_ >= GPS_BAD_CONFIRM_TICKS)
        {
            gps_confirmed_fault_ = true;
        }
    }
}

void StateMachine::updateImuPersistence(bool imu_ok)
{
    if (imu_ok)
    {
        imu_good_count_++;
        imu_bad_count_ = 0;

        if (imu_good_count_ >= IMU_GOOD_RECOVER_TICKS)
        {
            imu_confirmed_fault_ = false;
        }
    }
    else
    {
        imu_bad_count_++;
        imu_good_count_ = 0;

        if (imu_bad_count_ >= IMU_BAD_CONFIRM_TICKS)
        {
            imu_confirmed_fault_ = true;
        }
    }
}

Severity StateMachine::evaluateSeverity(const Inputs& in) const
{
    const bool battery_critical = (in.battery_level <= CRITICAL_BATTERY_THRESHOLD);
    const bool battery_low = (in.battery_level <= LOW_BATTERY_THRESHOLD);

    if (battery_critical || imu_confirmed_fault_)
    {
        return Severity::CRITICAL;
    }

    if (battery_low || gps_confirmed_fault_)
    {
        return Severity::DEGRADED;
    }

    return Severity::NONE;
}

State StateMachine::nextNonCriticalState(const Inputs& in, Severity severity) const
{
    switch (current_state_)
    {
    case State::BOOT:
        if (!in.mission_cmd)
        {
            return State::IDLE;
        }
        return (severity == Severity::DEGRADED) ? State::DEGRADED : State::MISSION;

    case State::IDLE:
        if (!in.mission_cmd)
        {
            return State::IDLE;
        }
        return (severity == Severity::DEGRADED) ? State::DEGRADED : State::MISSION;

    case State::MISSION:
        if (!in.mission_cmd)
        {
            return State::IDLE;
        }
        if (severity == Severity::DEGRADED)
        {
            return State::DEGRADED;
        }
        return State::MISSION;

    case State::DEGRADED:
        if (!in.mission_cmd)
        {
            return State::IDLE;
        }
        if (severity == Severity::NONE)
        {
            return State::MISSION;
        }
        return State::DEGRADED;

    case State::SAFE:
        return State::SAFE;

    default:
        return State::SAFE;
    }
}

Outputs StateMachine::buildOutputs(const Inputs& in, Severity severity) const
{
    Outputs out{};
    out.state = current_state_;
    out.payload_enabled = (current_state_ == State::MISSION || current_state_ == State::DEGRADED);
    out.mission_abort = (current_state_ == State::SAFE);
    out.low_battery = (in.battery_level <= LOW_BATTERY_THRESHOLD);
    out.gps_fault = gps_confirmed_fault_;
    out.imu_fault = imu_confirmed_fault_;
    out.severity = severity;
    return out;
}

Outputs StateMachine::step(const Inputs& in)
{
    updateGpsPersistence(in.gps_ok);
    updateImuPersistence(in.imu_ok);

    const Severity severity = evaluateSeverity(in);

    if (safe_latched_)
    {
        current_state_ = State::SAFE;
    }
    else if (severity == Severity::CRITICAL)
    {
        safe_latched_ = true;
        current_state_ = State::SAFE;
    }
    else
    {
        current_state_ = nextNonCriticalState(in, severity);
    }

    return buildOutputs(in, severity);
}