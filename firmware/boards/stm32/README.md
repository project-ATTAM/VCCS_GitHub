# STM32H723ZGT6 board example

Wires the portable core to the STM32 HAL. The core itself is unchanged, this
folder only provides the board glue.

## Files
- `main_stm32.cpp`, calls `vccs_tick_isr()` from a 100 Hz timer ISR and exposes
 `vccs_committed_edges()`.
- `STM32H723VCCS.ld`, memory map pinning each tier to DTCM / AXI SRAM / Flash.

## Build (STM32CubeIDE / arm-none-eabi)
1. Add `../../include`, `../../src`, and `..` (for `vccs_default_config.h`) to
 the include paths.
2. Add the portable core sources (`../../src/*.cpp`) plus `main_stm32.cpp`.
3. Use `STM32H723VCCS.ld` as the linker script.
4. Call `vccs_tick_isr()` from your 100 Hz timer interrupt.

## Memory tiers
| Tier | Region | Property |
| :--- | :--- | :--- |
| Cone | DTCM (128 KB) | zero-wait, CPU-only |
| Consolidation | AXI SRAM (512 KB) | DMA-capable |
| Memory | Flash (1 MB) | append-only |

See [../../../docs/05-hardware-embedded.md](../../../docs/05-hardware-embedded.md).