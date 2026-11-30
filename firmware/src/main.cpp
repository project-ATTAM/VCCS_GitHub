// Host demo for the portable VCCS core.
// Build: see ../Makefile (make / make test).

#include "vccs.h"
#include "vccs_default_config.h"

#include <stdio.h>

int main() {
    vccs::VCCS cognition = vccs::make_default_vccs();
    unsigned n = 0;
    const char* const* palette = vccs::default_palette(n);

    const uint32_t steps = 200000;
    for (uint32_t tick = 0; tick < steps; ++tick) {
        cognition.step(palette[tick % n], 0.001f, tick / 10u);

        if (tick % 50000u == 0u) {
            printf("tick %6u  visited %6u  committed %u  cone %u\n",
                   tick, cognition.visited(), cognition.committed(),
                   cognition.cone().size());
        }
    }

    printf("done: visited=%u committed=%u (cone capped at %u)\n",
           cognition.visited(), cognition.committed(),
           cognition.cone().max_active());
    return 0;
}