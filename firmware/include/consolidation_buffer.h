#ifndef VCCS_CONSOLIDATION_BUFFER_H
#define VCCS_CONSOLIDATION_BUFFER_H

#include "vccs_types.h"

namespace vccs {

class ConsolidationBuffer {
public:
    static constexpr uint16_t kCapacity = 1024;

    ConsolidationBuffer();

    void reset();

    void set_decay_lambda(float lambda) { decay_lambda_ = lambda; }

    void observe(NodeID from, NodeID to, float cost, uint32_t tick);

    bool find(NodeID from, NodeID to, EdgeCandidate& out) const;

    uint16_t probe_count() const { return probe_count_; }

    EdgeCandidate* begin() { return entries_; }
    EdgeCandidate* end()   { return entries_ + kCapacity; }
    const EdgeCandidate* begin() const { return entries_; }
    const EdgeCandidate* end()   const { return entries_ + kCapacity; }

private:
    EdgeCandidate* locate(NodeID from, NodeID to);
    EdgeCandidate entries_[kCapacity];
    uint16_t       probe_count_;
    uint32_t       tick_;
    float          decay_lambda_;
};

}  // namespace vccs

#endif  // VCCS_CONSOLIDATION_BUFFER_H