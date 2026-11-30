cmake_minimum_required(VERSION 3.16)
project(vccs CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

add_compile_options(-Wall -Wextra)

# Portable core (no HAL dependency).
add_library(vccs_core STATIC
    src/coordinate.cpp
    src/cordic.cpp
    src/excitation_cone.cpp
    src/consolidation_buffer.cpp
    src/guardian.cpp
    src/invariant_memory.cpp
    src/vccs.cpp
    src/platform_host.cpp
)
target_include_directories(vccs_core PUBLIC include boards)

# Host demo.
add_executable(vccs_demo src/main.cpp)
target_link_libraries(vccs_demo PRIVATE vccs_core)

# Guarantee tests.
enable_testing()
add_executable(test_guarantees tests/test_guarantees.cpp)
target_link_libraries(test_guarantees PRIVATE vccs_core)
add_test(NAME guarantees COMMAND test_guarantees)