# VCCS Firmware, Portable Core + Board Examples

![ci](https://github.com/OWNER/ATTAM/actions/workflows/ci.yml/badge.svg)
![license](https://img.shields.io/badge/license-noncommercial-orange.svg)

A portable C++17 reference implementation of the Virtual Crystal Cognitive
Substrate. The core has **no HAL dependency**; a thin Platform Abstraction Layer
and per-board glue let the same genome run on host, STM32H723, and ESP32-S3.

## Layout

```
firmware/
├── include/ Public headers (core + PAL)
├── src/ Portable implementation (+ host PAL)
├── tests/ Guarantee tests (assert the invariants, non-zero on fail)
├── boards/ Board examples (each reuses the same core)
│ ├── vccs_default_config.h Shared default config + palette
│ ├── stm32/ STM32H723: HAL glue + linker script
│ └── esp32s3/ ESP32-S3: dual-core FreeRTOS + PlatformIO
├── CMakeLists.txt Host build + CTest
├── Makefile Host build + guarantee tests
└── README.md
```

## Build and test (host)

```bash
cmake -S . -B build && cmake --build build
ctest --test-dir build --output-on-failure # runs the guarantee tests
```

or, without CMake:

```bash
make test # builds and runs tests/test_guarantees.cpp
make run # builds and runs the host demo
```

The guarantee tests assert the architecture's core claims and **exit non-zero on
any failure**, so they gate CI:

- determinism (same seed + experience ⇒ same node; different seed ⇒ different)
- bounded active cone (≤ 512, saturates at the cap)
- non-zero, sublinear memory growth (< 1 % of experience)
- Guardian energy/rate enforcement and projection to the feasible set

## Platform Abstraction Layer

`include/vccs_platform.h` defines three symbols each target implements:

```cpp
namespace vccs {
void platform_init();
uint32_t platform_now_ms();
float platform_energy();
}
```

The core never calls a HAL directly. Host, STM32, and ESP32-S3 each provide these
(one implementation per board; the host version is `src/platform_host.cpp`).

## Memory tiers

| Tier | Component | STM32H723 | ESP32-S3 |
| :--- | :--- | :--- | :--- |
| 0 | ExcitationCone | DTCM (128 KB) | internal SRAM (≤512 KB) |
| 1 | ConsolidationBuffer | AXI SRAM (512 KB) | PSRAM (or SRAM) |
| 2 | InvariantMemory | Flash (1 MB) | NVS / flash |

The STM32 linker script asserts the cone never exceeds its DTCM budget. On the
ESP32-S3 the cognition task is pinned to core 0 and telemetry to core 1.

## The commit path

An edge is committed only when **all** hold:

1. `repetitions >= repetition_threshold` (default 10)
2. `variance / (repetitions - 1) < variance_threshold`
3. `mean_cost / (variance + eps) >= confidence_threshold`
4. `Guardian.approves_commit(cost)` (energy budget)

Commit is rare; the flash-endurance budget (≈ one write every 172 s for a 10-year
life) is enforced by the rate limiter and daily write budget.

## Board examples

- **Host**, `src/main.cpp`.
- **STM32H723**, `boards/stm32/` (`main_stm32.cpp` + linker script); call
 `vccs_tick_isr()` from a timer ISR.
- **ESP32-S3**, `boards/esp32s3/` (`main_esp32s3.cpp`, dual-core, `platformio.ini`).

See the per-board READMEs and [../docs/05-hardware-embedded.md](../docs/05-hardware-embedded.md).

## Scope

A reference implementation, not a turnkey product. The portable core is complete
and tested; the board examples are starting points for your own port.