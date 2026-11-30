#ifndef VCCS_EXCITATION_CONE_H
#define VCCS_EXCITATION_CONE_H

#include "vccs_types.h"

namespace vccs {

class ExcitationCone {
public:
    ExcitationCone();

    void reset();

    void set_intent(const Vec3& intent);
    const Vec3& intent() const { return intent_; }

    void set_radius(float r) { radius_ = r; }
    float radius() const { return radius_; }

    const Vec3& center() const { return center_; }

    uint16_t size() const { return count_; }
    bool empty() const { return count_ == 0; }
    bool full() const { return count_ >= kMaxActive; }

    bool contains(NodeID id) const;

    void update(NodeID id);

    NodeID at(uint16_t i) const { return nodes_[i]; }

    uint16_t max_active() const { return kMaxActive; }

private:
    Vec3    center_;
    Vec3    intent_;
    float   radius_;
    uint16_t count_;
    uint16_t head_;
    NodeID  nodes_[kMaxActive];
};

}  // namespace vccs

#endif  // VCCS_EXCITATION_CONE_H