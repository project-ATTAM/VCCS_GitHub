// Host implementation of the Platform Abstraction Layer.

#include "vccs_platform.h"

#include <chrono>

namespace vccs {

void platform_init() {}

uint32_t platform_now_ms() {
    using namespace std::chrono;
    static const auto start = steady_clock::now();
    return static_cast<uint32_t>(
        duration_cast<milliseconds>(steady_clock::now() - start).count());
}

float platform_energy() {
    return 0.0f;
}

}  // namespace vccs