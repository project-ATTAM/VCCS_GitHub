# Illustrative CMake build for the ESP32-S3 board example.
# Requires the Arduino/ESP32-S3 toolchain; the portable core is platform-neutral.

cmake_minimum_required(VERSION 3.16)
project(vccs_esp32s3 CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

file(GLOB VCCS_CORE ${CMAKE_CURRENT_SOURCE_DIR}/../../src/*.cpp)

add_executable(vccs_esp32s3 main_esp32s3.cpp ${VCCS_CORE})

target_include_directories(vccs_esp32s3 PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../../include
    ${CMAKE_CURRENT_SOURCE_DIR}/..
)