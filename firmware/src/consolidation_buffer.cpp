#include "consolidation_buffer.h"

#include <math.h>
#include <string.h>

namespace vccs {

namespace {

inline uint32_t edge_hash(NodeID from, NodeID to) {
    uint64_t h = from * 0x9E3779B97F4A7C15ULL ^ (to + 0x517CC1B727220A95ULL);
    h ^= h >> 33;
    h *= 0xFF51AFD7ED558CCDULL;
    h ^= h >> 33;
    return static_cast<uint32_t>(h);
}

}  // namespace

ConsolidationBuffer::ConsolidationBuffer()
    : probe_count_(0), tick_(0), decay_lambda_(0.0f) {
    reset();
}

void ConsolidationBuffer::reset() {
    memset(entries_, 0, sizeof(entries_));
    probe_count_ = 0;
    tick_ = 0;
}

EdgeCandidate* ConsolidationBuffer::locate(NodeID from, NodeID to) {
    uint32_t start = edge_hash(from, to) % kCapacity;
    for (uint16_t i = 0; i < kCapacity; ++i) {
        uint16_t idx = static_cast<uint16_t>((start + i) % kCapacity);
        EdgeCandidate& e = entries_[idx];
        if (e.repetitions == 0) {
            e.from = from;
            e.to = to;
            return &e;
        }
        if (e.from == from && e.to == to) {
            return &e;
        }
    }
    return nullptr;
}

void ConsolidationBuffer::observe(NodeID from, NodeID to, float cost,
                                  uint32_t tick) {
    tick_ = tick;
    EdgeCandidate* e = locate(from, to);
    if (e == nullptr) {
        // Table full: evict the least-recently-updated candidate (LRU) and retry.
        uint16_t victim = 0;
        for (uint16_t i = 1; i < kCapacity; ++i) {
            if (entries_[i].last_update < entries_[victim].last_update) {
                victim = i;
            }
        }
        memset(&entries_[victim], 0, sizeof(EdgeCandidate));
        e = locate(from, to);
        if (e == nullptr) {
            return;
        }
    }

    if (e->repetitions == 0) {
        e->mean_cost = cost;
        e->m2 = 0.0f;
        e->repetitions = 1;
        e->first_seen = tick;
        e->last_seen = tick;
        e->persistence = 1.0f;
        e->last_update = tick;
        ++probe_count_;
        return;
    }

    if (decay_lambda_ > 0.0f && e->last_update) {
        uint32_t dt = tick - e->last_update;
        if (dt > 0) {
            e->persistence *= expf(-decay_lambda_ * static_cast<float>(dt));
        }
    }
    e->persistence += 1.0f;
    e->last_update = tick;

    float delta = cost - e->mean_cost;
    e->mean_cost += delta / static_cast<float>(e->repetitions + 1);
    e->m2 += delta * (cost - e->mean_cost);
    ++e->repetitions;
    e->last_seen = tick;
}

bool ConsolidationBuffer::find(NodeID from, NodeID to,
                               EdgeCandidate& out) const {
    uint32_t start = edge_hash(from, to) % kCapacity;
    for (uint16_t i = 0; i < kCapacity; ++i) {
        uint16_t idx = static_cast<uint16_t>((start + i) % kCapacity);
        const EdgeCandidate& e = entries_[idx];
        if (e.repetitions == 0) {
            return false;
        }
        if (e.from == from && e.to == to) {
            out = e;
            return true;
        }
    }
    return false;
}

}  // namespace vccs