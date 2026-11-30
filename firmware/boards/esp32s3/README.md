# ESP32-S3 board example

The portable core on an ESP32-S3 (Arduino framework). No core changes, only this
glue file. The S3 (dual-core 240 MHz, up to 512 KB SRAM, optional PSRAM) gives
the bounded core plenty of headroom, so it is not laggy.

## Files
- `main_esp32s3.cpp`, Arduino `setup()`/`loop()` running the core at ~1 kHz.
- `CMakeLists.txt`, illustrative build (requires the Arduino/ESP32-S3 toolchain).

## Build (PlatformIO)
Create a `platformio.ini` alongside this folder:
```ini
[env:esp32-s3-devkitc-1]
platform = espressif32
board = esp32-s3-devkitc-1
framework = arduino
board_build.flash_mode = qio
build_flags = -I../../include -I.. -std=c++17
src_filter = +<main_esp32s3.cpp> +<../../src/*.cpp>
```
Then `pio run -t upload`.

## Build (Arduino IDE)
Select the "ESP32S3 Dev Module" board, add `../../include`, `../../src`, and `..`
to the sketch include paths, and include the core `.cpp` files.

## Memory tiers on ESP32-S3
| Tier | Region | Property |
| :--- | :--- | :--- |
| Cone | internal SRAM (≤512 KB) | fast, CPU-only |
| Consolidation | PSRAM (if fitted) or SRAM | large, DMA-capable |
| Memory | NVS / flash | append-only, power-fail safe |

The core is identical to the STM32 and host builds; only the substrate differs.
For lower latency, the loop can be pinned to core 0 while serial runs on core 1.