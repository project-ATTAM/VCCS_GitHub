#ifndef VCCS_INVARIANT_MEMORY_H
#define VCCS_INVARIANT_MEMORY_H

#include "vccs_types.h"

namespace vccs {

class Guardian;

struct CommitPolicy {
    uint16_t repetition_threshold  = 10;
    float    variance_threshold    = 0.1f;
    float    confidence_threshold  = 0.95f;
    uint32_t check_interval_ms     = 5000;
    uint32_t daily_budget          = 500;
    uint32_t span_threshold        = 0;     // 0 disables the span gate
    float    persistence_lambda    = 0.0f;  // per-tick forgetting (0 disables)
    float    persistence_threshold = 0.0f;
    bool     crowding              = true;  // merge weakest edges when full
    uint32_t commit_interval_ticks = 0;     // flash rate-limit window (0 = off)
    uint32_t commit_budget         = 0;     // max commits per window (0 = off)
    bool     adaptive              = false; // adapt repetition threshold to density
};

class InvariantMemory {
public:
    static constexpr uint16_t kCapacity = 2048;

    InvariantMemory();

    void reset();

    void configure(const CommitPolicy& policy) { policy_ = policy; }
    const CommitPolicy& policy() const { return policy_; }
    CommitPolicy& policy() { return policy_; }

    bool should_commit(const EdgeCandidate& e, uint32_t now_ms,
                       float energy_cost, Guardian& guardian) const;

    bool commit(const EdgeCandidate& e, uint32_t now_tick);

    bool contains(NodeID from, NodeID to) const;

    bool remove_edge(NodeID from, NodeID to);
    bool set_weight(NodeID from, NodeID to, float weight);
    bool load_record(const EdgeRecord& rec);

    uint16_t size() const { return count_; }
    bool full() const { return count_ >= kCapacity; }

    uint16_t merge_count() const { return merge_count_; }
    uint16_t crowd_merge();

    uint32_t writes() const { return writes_; }
    uint32_t endurance_remaining(uint32_t cycles) const;

    bool feedback(NodeID from, NodeID to, bool success);

    EdgeRecord* begin() { return edges_; }
    EdgeRecord* end()   { return edges_ + count_; }
    const EdgeRecord* begin() const { return edges_; }
    const EdgeRecord* end()   const { return edges_ + count_; }

private:
    EdgeRecord   edges_[kCapacity];
    uint16_t     count_;
    uint16_t     merge_count_;
    CommitPolicy policy_;
    uint32_t     last_check_ms_;
    uint32_t     writes_today_;
    uint32_t     budget_day_;
    uint32_t     writes_;
    uint32_t     window_start_;
    uint32_t     window_writes_;
};

}  // namespace vccs

#endif  // VCCS_INVARIANT_MEMORY_H