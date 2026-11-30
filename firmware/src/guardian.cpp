#include "guardian.h"

#include <math.h>

namespace vccs {

Guardian::Guardian()
    : energy_(0.0f),
      energy_cap_(1e18f),
      max_rate_(1.0f),
      forbidden_count_(0) {}

void Guardian::add_energy(float amount) {
    if (amount > 0.0f) {
        energy_ += amount;
        if (energy_ > energy_cap_) {
            energy_ = energy_cap_;
        }
    }
}

bool Guardian::add_forbidden(const Vec3& region, float radius) {
    if (forbidden_count_ >= kMaxForbidden) {
        return false;
    }
    forbidden_[forbidden_count_].center = region;
    forbidden_[forbidden_count_].radius = radius;
    ++forbidden_count_;
    return true;
}

void Guardian::clear_forbidden() {
    forbidden_count_ = 0;
}

bool Guardian::energy_available(float cost) const {
    return energy_ >= cost;
}

bool Guardian::within_rate(float delta) const {
    return fabsf(delta) <= max_rate_;
}

bool Guardian::region_allowed(const Vec3& p) const {
    for (uint16_t i = 0; i < forbidden_count_; ++i) {
        const Forbidden& f = forbidden_[i];
        float dx = p.x - f.center.x;
        float dy = p.y - f.center.y;
        float dz = p.z - f.center.z;
        if (sqrtf(dx * dx + dy * dy + dz * dz) < f.radius) {
            return false;
        }
    }
    return true;
}

bool Guardian::approves_commit(float cost) const {
    return energy_available(cost);
}

bool Guardian::permits_action(const Vec3& p, float delta) const {
    return region_allowed(p) && within_rate(delta) && energy_available(0.0f);
}

Vec3 Guardian::project(const Vec3& p) const {
    float x = p.x, y = p.y, z = p.z;
    for (uint16_t i = 0; i < forbidden_count_; ++i) {
        const Forbidden& f = forbidden_[i];
        float dx = x - f.center.x;
        float dy = y - f.center.y;
        float dz = z - f.center.z;
        float d = sqrtf(dx * dx + dy * dy + dz * dz);
        if (d < f.radius) {
            if (d < 1e-6f) {
                dx = 1.0f; dy = 0.0f; dz = 0.0f; d = 1.0f;
            }
            float s = f.radius / d;
            x = f.center.x + dx * s;
            y = f.center.y + dy * s;
            z = f.center.z + dz * s;
        }
    }
    float m = sqrtf(x * x + y * y + z * z);
    if (m > max_rate_ && m > 0.0f) {
        float s = max_rate_ / m;
        x *= s; y *= s; z *= s;
    }
    return Vec3{x, y, z};
}

void Guardian::spend(float cost) {
    energy_ -= cost;
    if (energy_ < 0.0f) {
        energy_ = 0.0f;
    }
}

}  // namespace vccs