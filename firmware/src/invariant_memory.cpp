#include "invariant_memory.h"

#include "guardian.h"
#include <math.h>

namespace vccs {

InvariantMemory::InvariantMemory()
    : count_(0),
      merge_count_(0),
      policy_{10, 0.1f, 0.95f, 5000u, 500u, 0u, 0.0f, 0.0f, true, 0u, 0u, false},
      last_check_ms_(0),
      writes_today_(0),
      budget_day_(0),
      writes_(0),
      window_start_(0),
      window_writes_(0) {
    reset();
}

void InvariantMemory::reset() {
    count_ = 0;
    merge_count_ = 0;
    writes_ = 0;
    window_start_ = 0;
    window_writes_ = 0;
}

bool InvariantMemory::contains(NodeID from, NodeID to) const {
    for (uint16_t i = 0; i < count_; ++i) {
        if (edges_[i].from == from && edges_[i].to == to) {
            return true;
        }
    }
    return false;
}

bool InvariantMemory::should_commit(const EdgeCandidate& e, uint32_t now_ms,
                                    float energy_cost,
                                    Guardian& guardian) const {
    (void)now_ms;
    if (e.repetitions < policy_.repetition_threshold) {
        return false;
    }
    if (policy_.span_threshold > 0u &&
        (e.last_seen - e.first_seen) < policy_.span_threshold) {
        return false;
    }
    float variance = e.m2;
    if (e.repetitions > 1) {
        variance = e.m2 / static_cast<float>(e.repetitions - 1);
    }
    if (variance > policy_.variance_threshold) {
        return false;
    }

    float stddev = sqrtf(variance);
    float confidence = (stddev > 1e-6f) ? (e.mean_cost / stddev) : 1e6f;
    if (confidence < policy_.confidence_threshold) {
        return false;
    }

    if (policy_.persistence_threshold > 0.0f &&
        e.persistence < policy_.persistence_threshold) {
        return false;
    }

    if (!guardian.approves_commit(energy_cost)) {
        return false;
    }

    return true;
}

bool InvariantMemory::commit(const EdgeCandidate& e, uint32_t now_tick) {
    if (contains(e.from, e.to)) {
        return false;
    }
    if (policy_.commit_interval_ticks > 0u && policy_.commit_budget > 0u) {
        if (now_tick - window_start_ >= policy_.commit_interval_ticks) {
            window_start_ = now_tick;
            window_writes_ = 0;
        }
        if (window_writes_ >= policy_.commit_budget) {
            return false;
        }
    }
    if (full()) {
        if (!policy_.crowding) {
            return false;
        }
        crowd_merge();
        if (full()) {
            return false;
        }
    }
    float variance = (e.repetitions > 1)
                         ? e.m2 / static_cast<float>(e.repetitions - 1)
                         : 0.0f;
    float stddev = sqrtf(variance);
    float confidence = (stddev > 1e-6f) ? (e.mean_cost / stddev) : 1e6f;

    EdgeRecord& rec = edges_[count_++];
    rec.from = e.from;
    rec.to = e.to;
    rec.stable_cost = e.mean_cost;
    rec.confidence = confidence;
    rec.flags = 0;
    rec.merged = 1;
    rec.weight = 1.0f;
    ++writes_;
    ++window_writes_;
    return true;
}

bool InvariantMemory::remove_edge(NodeID from, NodeID to) {
    for (uint16_t i = 0; i < count_; ++i) {
        if (edges_[i].from == from && edges_[i].to == to) {
            edges_[i] = edges_[--count_];
            return true;
        }
    }
    return false;
}

bool InvariantMemory::set_weight(NodeID from, NodeID to, float weight) {
    for (uint16_t i = 0; i < count_; ++i) {
        if (edges_[i].from == from && edges_[i].to == to) {
            edges_[i].weight = weight;
            return true;
        }
    }
    return false;
}

uint32_t InvariantMemory::endurance_remaining(uint32_t cycles) const {
    return (cycles > writes_) ? (cycles - writes_) : 0u;
}

bool InvariantMemory::load_record(const EdgeRecord& rec) {
    if (count_ >= kCapacity || contains(rec.from, rec.to)) {
        return false;
    }
    edges_[count_++] = rec;
    return true;
}

bool InvariantMemory::feedback(NodeID from, NodeID to, bool success) {
    for (uint16_t i = 0; i < count_; ++i) {
        if (edges_[i].from == from && edges_[i].to == to) {
            if (success) {
                float w = edges_[i].weight * 1.1f;
                edges_[i].weight = (w > 100.0f) ? 100.0f : w;
            } else {
                float w = edges_[i].weight * 0.9f;
                if (w < 0.1f) {
                    edges_[i] = edges_[--count_];
                    return true;
                }
                edges_[i].weight = w;
            }
            return true;
        }
    }
    return false;
}

uint16_t InvariantMemory::crowd_merge() {
    if (count_ == 0) {
        return 0;
    }
    uint16_t drop = static_cast<uint16_t>(count_ / 10);
    if (drop == 0) {
        drop = 1;
    }

    for (uint16_t d = 0; d < drop; ++d) {
        uint16_t weakest = 0;
        for (uint16_t i = 1; i < count_; ++i) {
            if (edges_[i].confidence < edges_[weakest].confidence) {
                weakest = i;
            }
        }
        edges_[weakest] = edges_[--count_];
    }
    merge_count_ = static_cast<uint16_t>(merge_count_ + drop);
    return drop;
}

}  // namespace vccs