#ifndef VCCS_DEFAULT_CONFIG_H
#define VCCS_DEFAULT_CONFIG_H

#include "vccs.h"

namespace vccs {

// A shared default configuration so every board example starts identically.
inline VCCS make_default_vccs() {
    VCCSConfig c;
    c.seed = 0x6A6E65u;
    c.commit.repetition_threshold = 10;
    c.commit.variance_threshold = 0.1f;
    c.commit.confidence_threshold = 0.95f;
    c.commit.check_interval_ms = 5000u;
    c.commit.daily_budget = 500u;
    c.energy_budget = 1000.0f;
    c.max_rate = 1.0f;
    return VCCS(c);
}

// A tiny reusable experience palette for the examples.
inline const char* const* default_palette(unsigned& count) {
    static const char* const palette[] = {
        "scene:0", "scene:1", "scene:2", "scene:3",
        "scene:4", "scene:5", "scene:6", "scene:7",
    };
    count = sizeof(palette) / sizeof(palette[0]);
    return palette;
}

}  // namespace vccs

#endif  // VCCS_DEFAULT_CONFIG_H