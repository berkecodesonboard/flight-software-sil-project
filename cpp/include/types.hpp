#pragma once

#include <string>

enum class State
{
    BOOT,
    IDLE,
    MISSION,
    DEGRADED,
    SAFE
};

enum class Severity
{
    NONE,
    DEGRADED,
    CRITICAL
};

struct Inputs
{
    int time{};
    double battery_level{};
    bool gps_ok{};
    bool imu_ok{};
    bool mission_cmd{};
};

struct Outputs
{
    State state{State::BOOT};
    bool payload_enabled{false};
    bool mission_abort{false};
    bool low_battery{false};
    bool gps_fault{false};
    bool imu_fault{false};
    Severity severity{Severity::NONE};
};

inline std::string toString(State s)
{
    switch (s)
    {
    case State::BOOT: return "BOOT";
    case State::IDLE: return "IDLE";
    case State::MISSION: return "MISSION";
    case State::DEGRADED: return "DEGRADED";
    case State::SAFE: return "SAFE";
    default: return "UNKNOWN";
    }
}

inline std::string toString(Severity s)
{
    switch (s)
    {
    case Severity::NONE: return "NONE";
    case Severity::DEGRADED: return "DEGRADED";
    case Severity::CRITICAL: return "CRITICAL";
    default: return "UNKNOWN";
    }
}

inline int boolToInt(bool value)
{
    return value ? 1 : 0;
}