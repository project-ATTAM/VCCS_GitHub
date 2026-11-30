#include "excitation_cone.h"

namespace vccs {

ExcitationCone::ExcitationCone()
    : center_{0.0f, 0.0f, 0.0f},
      intent_{0.0f, 0.0f, 0.0f},
      radius_(1.0f),
      count_(0),
      head_(0) {
    for (uint16_t i = 0; i < kMaxActive; ++i) {
        nodes_[i] = kInvalidNode;
    }
}

void ExcitationCone::reset() {
    center_ = Vec3{0.0f, 0.0f, 0.0f};
    intent_ = Vec3{0.0f, 0.0f, 0.0f};
    radius_ = 1.0f;
    count_ = 0;
    head_ = 0;
    for (uint16_t i = 0; i < kMaxActive; ++i) {
        nodes_[i] = kInvalidNode;
    }
}

void ExcitationCone::set_intent(const Vec3& intent) {
    intent_ = intent;
}

bool ExcitationCone::contains(NodeID id) const {
    for (uint16_t i = 0; i < count_; ++i) {
        if (nodes_[i] == id) {
            return true;
        }
    }
    return false;
}

void ExcitationCone::update(NodeID id) {
    if (count_ < kMaxActive) {
        nodes_[count_++] = id;
        return;
    }
    nodes_[head_] = id;
    head_ = (head_ + 1) % kMaxActive;
}

}  // namespace vccs