#ifndef VCCS_COORDINATE_H
#define VCCS_COORDINATE_H

#include "vccs_types.h"

namespace vccs {

class CoordinateGenerator {
public:
    explicit CoordinateGenerator(uint64_t seed = 0x6A6E65u) : seed_(seed) {}

    void seed(uint64_t s) { seed_ = s; }
    uint64_t seed_value() const { return seed_; }

    // Content-addressed FNV-1a 64; identical to the Python VirtualCrystal.
    NodeID generate(const char* experience) const;

    static bool deterministic(uint64_t seed, const char* experience);

private:
    uint64_t seed_;
};

}  // namespace vccs

#endif  // VCCS_COORDINATE_H