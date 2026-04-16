#pragma once

#include "types.hpp"

class StateMachine
{
public:
    StateMachine();

    void reset();
    Outputs step(const Inputs& in);

private:
    void updateGpsPersistence(bool gps_ok);
    void updateImuPersistence(bool imu_ok);
    Severity evaluateSeverity(const Inputs& in) const;
    State nextNonCriticalState(const Inputs& in, Severity severity) const;
    Outputs buildOutputs(const Inputs& in, Severity severity) const;

private:
    State current_state_{State::BOOT};
    bool safe_latched_{false};

    int gps_bad_count_{0};
    int gps_good_count_{0};
    int imu_bad_count_{0};
    int imu_good_count_{0};

    bool gps_confirmed_fault_{false};
    bool imu_confirmed_fault_{false};

    static constexpr double LOW_BATTERY_THRESHOLD = 30.0;
    static constexpr double CRITICAL_BATTERY_THRESHOLD = 15.0;

    static constexpr int GPS_BAD_CONFIRM_TICKS = 2;
    static constexpr int GPS_GOOD_RECOVER_TICKS = 2;
    static constexpr int IMU_BAD_CONFIRM_TICKS = 2;
    static constexpr int IMU_GOOD_RECOVER_TICKS = 2;
};