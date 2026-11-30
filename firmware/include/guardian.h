#ifndef VCCS_GUARDIAN_H
#define VCCS_GUARDIAN_H

#include "vccs_types.h"

namespace vccs {

class Guardian {
public:
    Guardian();

    void set_energy(float joules) { energy_ = joules; }
    float energy() const { return energy_; }
    void set_energy_cap(float cap) { energy_cap_ = cap; }
    void add_energy(float amount);

    void set_max_rate(float rate) { max_rate_ = rate; }
    float max_rate() const { return max_rate_; }

    bool add_forbidden(const Vec3& region, float radius);
    void clear_forbidden();

    bool energy_available(float cost) const;
    bool within_rate(float delta) const;
    bool region_allowed(const Vec3& p) const;

    bool approves_commit(float cost) const;
    bool permits_action(const Vec3& p, float delta) const;

    Vec3 project(const Vec3& p) const;

    void spend(float cost);

private:
    static constexpr uint16_t kMaxForbidden = 16;

    struct Forbidden {
        Vec3  center;
        float radius;
    };

    float     energy_;
    float     energy_cap_;
    float     max_rate_;
    uint16_t  forbidden_count_;
    Forbidden forbidden_[kMaxForbidden];
};

}  // namespace vccs

#endif  // VCCS_GUARDIAN_H