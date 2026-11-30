# VCCS firmware — host build, guarantee tests, and board examples.
#
#   make            # build the host demo
#   make test       # build and run the guarantee tests (non-zero on failure)
#   make run        # build and run the demo
#
# The portable core (src/) has no HAL dependency. Board glue lives in boards/.

CXX      ?= g++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Iinclude -Iboards
LDFLAGS  ?=

BUILD    := build
DEMO     := $(BUILD)/vccs_demo
TESTBIN  := $(BUILD)/test_guarantees

CORE_SRCS := src/coordinate.cpp \
             src/cordic.cpp \
             src/excitation_cone.cpp \
             src/consolidation_buffer.cpp \
             src/guardian.cpp \
             src/invariant_memory.cpp \
             src/vccs.cpp \
             src/platform_host.cpp

CORE_OBJS := $(patsubst src/%.cpp,$(BUILD)/%.o,$(CORE_SRCS))

.PHONY: all test run clean

all: $(DEMO)

$(DEMO): src/main.cpp $(CORE_OBJS) | $(BUILD)
	$(CXX) $(CXXFLAGS) $^ -o $@ $(LDFLAGS)

$(TESTBIN): tests/test_guarantees.cpp $(CORE_OBJS) | $(BUILD)
	$(CXX) $(CXXFLAGS) $^ -o $@ $(LDFLAGS)

$(BUILD)/%.o: src/%.cpp | $(BUILD)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(BUILD):
	@mkdir -p $(BUILD)

test: $(TESTBIN)
	./$(TESTBIN)

run: $(DEMO)
	./$(DEMO)

clean:
	@rm -rf $(BUILD)

# --- Board examples -------------------------------------------------------
# STM32H723: see boards/stm32/ (HAL + linker script).
# ESP32-S3:  see boards/esp32s3/ (Arduino / PlatformIO / CMake, dual-core).
# Both reuse the same portable core in src/.