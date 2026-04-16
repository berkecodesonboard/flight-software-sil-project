cmake_minimum_required(VERSION 3.16)

project(FSW_SIL_PROJECT LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(fsw_sil_demo
    cpp/src/main.cpp
    cpp/src/state_machine.cpp
)

target_include_directories(fsw_sil_demo PRIVATE
    cpp/include
)