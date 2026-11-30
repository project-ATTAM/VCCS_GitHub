// STM32H723ZGT6 board example.
// The portable core is unchanged; this file wires it to the HAL and implements
// the Platform Abstraction Layer. Call vccs_tick_isr() from a 100 Hz timer ISR.

#include "vccs.h"
#include "vccs_default_config.h"
#include "vccs_platform.h"

#include "stm32h7xx.h"

namespace vccs {
void platform_init() {}
uint32_t platform_now_ms() { return HAL_GetTick(); }
float platform_energy() { return 0.0f; }
}  // namespace vccs

namespace {
vccs::VCCS& cog() {
    static vccs::VCCS k = vccs::make_default_vccs();
    return k;
}
}  // namespace

extern "C" void vccs_init(void) {
    vccs::platform_init();
    (void)cog();
}

extern "C" void vccs_tick_isr(void) {
    static uint32_t tick = 0;
    unsigned n = 0;
    const char* const* palette = vccs::default_palette(n);
    cog().step(palette[tick % n], 0.001f, vccs::platform_now_ms());
    ++tick;
}

extern "C" int vccs_committed_edges(void) {
    return static_cast<int>(cog().committed());
}