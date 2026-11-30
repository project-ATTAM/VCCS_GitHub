#ifndef VCCS_TYPES_H
#define VCCS_TYPES_H

#include <stdint.h>
#include <stddef.h>

namespace vccs {

// 64-bit content address (matches the Python FNV-1a 64 hash exactly).
using NodeID = uint64_t;

constexpr uint16_t kMaxActive      = 512;
constexpr NodeID   kInvalidNode    = 0xFFFFFFFFFFFFFFFFULL;
constexpr float    kPi             = 3.14159265358979323846f;

struct Vec3 {
    float x;
    float y;
    float z;
};

struct EdgeKey {
    NodeID from;
    NodeID to;

    bool operator==(const EdgeKey& o) const {
        return from == o.from && to == o.to;
    }
};

struct EdgeCandidate {
    NodeID   from;
    NodeID   to;
    float    mean_cost;
    float    m2;
    uint16_t repetitions;
    uint32_t first_seen;
    uint32_t last_seen;
    float    persistence;
    uint32_t last_update;
};

struct EdgeRecord {
    NodeID   from;
    NodeID   to;
    float    stable_cost;
    float    confidence;
    uint16_t flags;
    uint16_t merged;
    float    weight;
};

}  // namespace vccs

#endif  // VCCS_TYPES_H