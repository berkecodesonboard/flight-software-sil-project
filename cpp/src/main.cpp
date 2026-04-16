#include "state_machine.hpp"
#include "types.hpp"

#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace fs = std::filesystem;

static std::string trim(const std::string& s)
{
    std::size_t start = 0;
    while (start < s.size() && std::isspace(static_cast<unsigned char>(s[start])))
    {
        ++start;
    }

    std::size_t end = s.size();
    while (end > start && std::isspace(static_cast<unsigned char>(s[end - 1])))
    {
        --end;
    }

    return s.substr(start, end - start);
}

static std::string toLowerCopy(std::string s)
{
    std::transform(
        s.begin(),
        s.end(),
        s.begin(),
        [](unsigned char c) { return static_cast<char>(std::tolower(c)); });

    return s;
}

static std::vector<std::string> splitCsvLine(const std::string& line)
{
    std::vector<std::string> tokens;
    std::stringstream ss(line);
    std::string cell;

    while (std::getline(ss, cell, ','))
    {
        tokens.push_back(trim(cell));
    }

    return tokens;
}

static bool parseBool(const std::string& s)
{
    const std::string v = toLowerCopy(trim(s));

    if (v == "1" || v == "true" || v == "yes")
    {
        return true;
    }

    if (v == "0" || v == "false" || v == "no")
    {
        return false;
    }

    throw std::runtime_error("Invalid boolean value in CSV: " + s);
}

static std::vector<Inputs> loadScenarioFromCsv(const fs::path& csv_path)
{
    std::ifstream file(csv_path);
    if (!file)
    {
        throw std::runtime_error("Could not open scenario file: " + csv_path.string());
    }

    std::string header_line;
    if (!std::getline(file, header_line))
    {
        throw std::runtime_error("Scenario file is empty: " + csv_path.string());
    }

    const auto headers = splitCsvLine(header_line);
    std::unordered_map<std::string, std::size_t> idx;

    for (std::size_t i = 0; i < headers.size(); ++i)
    {
        idx[toLowerCopy(headers[i])] = i;
    }

    const std::vector<std::string> required = {
        "time", "battery_level", "gps_ok", "imu_ok", "mission_cmd"
    };

    for (const auto& key : required)
    {
        if (idx.find(key) == idx.end())
        {
            throw std::runtime_error("Missing required CSV column: " + key);
        }
    }

    std::vector<Inputs> scenario;
    std::string line;

    while (std::getline(file, line))
    {
        if (trim(line).empty())
        {
            continue;
        }

        const auto cols = splitCsvLine(line);
        if (cols.size() < headers.size())
        {
            throw std::runtime_error("Malformed CSV row in: " + csv_path.string());
        }

        Inputs in{};
        in.time = std::stoi(cols[idx["time"]]);
        in.battery_level = std::stod(cols[idx["battery_level"]]);
        in.gps_ok = parseBool(cols[idx["gps_ok"]]);
        in.imu_ok = parseBool(cols[idx["imu_ok"]]);
        in.mission_cmd = parseBool(cols[idx["mission_cmd"]]);

        scenario.push_back(in);
    }

    if (scenario.empty())
    {
        throw std::runtime_error("Scenario has no data rows: " + csv_path.string());
    }

    return scenario;
}

static std::string scenarioBaseName(const fs::path& scenario_path)
{
    return scenario_path.stem().string();
}

static fs::path makeOutputLogPath(const fs::path& scenario_path)
{
    const std::string scenario_name = scenarioBaseName(scenario_path);
    fs::path out_dir = fs::path("outputs") / "logs";
    fs::create_directories(out_dir);

    return out_dir / (scenario_name + "_trace.csv");
}

static void writeLogHeader(std::ofstream& log)
{
    log << "time,battery_level,gps_ok,imu_ok,mission_cmd,"
        << "state,payload_enabled,mission_abort,low_battery,gps_fault,imu_fault,severity\n";
}

int main(int argc, char* argv[])
{
    try
    {
        if (argc != 2)
        {
            std::cerr << "Usage: fsw_sil_demo <scenario_csv_path>\n";
            return 1;
        }

        const fs::path scenario_path = argv[1];
        const std::string scenario_name = scenarioBaseName(scenario_path);
        const auto scenario = loadScenarioFromCsv(scenario_path);

        StateMachine sm;
        const fs::path log_path = makeOutputLogPath(scenario_path);
        std::ofstream log(log_path);

        if (!log)
        {
            throw std::runtime_error("Could not open output log file: " + log_path.string());
        }

        writeLogHeader(log);

        std::cout << "Running scenario: " << scenario_name << "\n";

        for (const auto& in : scenario)
        {
            const Outputs out = sm.step(in);

            log << in.time << ","
                << in.battery_level << ","
                << boolToInt(in.gps_ok) << ","
                << boolToInt(in.imu_ok) << ","
                << boolToInt(in.mission_cmd) << ","
                << toString(out.state) << ","
                << boolToInt(out.payload_enabled) << ","
                << boolToInt(out.mission_abort) << ","
                << boolToInt(out.low_battery) << ","
                << boolToInt(out.gps_fault) << ","
                << boolToInt(out.imu_fault) << ","
                << toString(out.severity) << "\n";

            std::cout
                << "t=" << in.time
                << " state=" << toString(out.state)
                << " sev=" << toString(out.severity)
                << " payload=" << boolToInt(out.payload_enabled)
                << " abort=" << boolToInt(out.mission_abort)
                << " gps_fault=" << boolToInt(out.gps_fault)
                << " imu_fault=" << boolToInt(out.imu_fault)
                << "\n";
        }

        std::cout << "Log written to: " << log_path.string() << "\n";
        return 0;
    }
    catch (const std::exception& e)
    {
        std::cerr << "[ERROR] " << e.what() << "\n";
        return 1;
    }
}