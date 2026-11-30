#ifndef VCCS_VCCS_H
#define VCCS_VCCS_H

#include "coordinate.h"
#include "excitation_cone.h"
#include "consolidation_buffer.h"
#include "invariant_memory.h"
#include "guardian.h"
#include "cordic.h"
#include "metric.h"

namespace vccs {

struct VCCSConfig {
    uint32_t    seed;
    CommitPolicy commit;
    float       energy_budget;
    float       max_rate;
    float       harvest = 0.0f;
};

class VCCS {
public:
    explicit VCCS(const VCCSConfig& config);

    void reset();

    // The coordinate is grown from the experience (content-addressed); phase
    // advances with energy and serves as the developmental clock.
    NodeID step(const char* experience, float energy_cost, uint32_t now_ms);

    void feedback(bool success);

    NodeID predict(const char* experience) const;
    NodeID predict_generalised(const char* experience) const;

    // Versioned binary snapshot codec (full state).
    static constexpr uint32_t kSnapMagic   = 0x56434353u;  // 'VCCS'
    static constexpr uint16_t kSnapVersion = 1;
    size_t serialize(uint8_t* buf, size_t cap) const;
    bool   deserialize(const uint8_t* buf, size_t len);

    ExcitationCone&       cone()       { return cone_; }
    ConsolidationBuffer&  experience() { return experience_; }
    InvariantMemory&      memory()     { return memory_; }
    Guardian&             guardian()   { return guardian_; }

    uint32_t committed() const { return memory_.size(); }
    uint32_t visited()   const { return visited_; }

private:
    static constexpr uint16_t kKnownCap = 4096;

    struct KnownEntry {
        NodeID node;
        char   exp[24];
    };

    void consolidate(NodeID previous, NodeID current, float cost,
                     uint32_t tick);
    void remember(NodeID node, const char* experience);
    const char* known_exp(NodeID node) const;
    void adapt();
    void crowd_merge_similar();

    CoordinateGenerator  crystal_;
    ExcitationCone       cone_;
    ConsolidationBuffer  experience_;
    InvariantMemory      memory_;
    Guardian             guardian_;
    KnownEntry           known_[kKnownCap];
    uint16_t             known_n_;
    uint32_t             base_threshold_;
    float                harvest_;
    NodeID               previous_;
    uint32_t             visited_;
    uint32_t             phase_;
    NodeID               last_from_;
    NodeID               last_to_;
    bool                 has_last_edge_;
    bool                 has_previous_;
};

}  // namespace vccs

#endif  // VCCS_VCCS_H