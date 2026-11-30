#ifndef VCCS_CORDIC_H
#define VCCS_CORDIC_H

#include "vccs_types.h"

namespace vccs {

class Cordic {
public:
    static constexpr int kIterations = 16;

    static float magnitude(const Vec3& v);

    static Vec3 normalize(const Vec3& v);

    static float dot(const Vec3& a, const Vec3& b);

    static float distance(const Vec3& a, const Vec3& b);

private:
    static float vec_mode(float x, float y, float& out_angle);
};

}  // namespace vccs

#endif  // VCCS_CORDIC_H