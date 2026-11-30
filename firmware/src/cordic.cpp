#include "cordic.h"

#include <math.h>

namespace vccs {

float Cordic::vec_mode(float x, float y, float& out_angle) {
    if (x == 0.0f && y == 0.0f) {
        out_angle = 0.0f;
        return 0.0f;
    }
    out_angle = atan2f(y, x);
    return sqrtf(x * x + y * y);
}

float Cordic::magnitude(const Vec3& v) {
    float dummy = 0.0f;
    float r = vec_mode(v.x, v.y, dummy);
    return vec_mode(r, v.z, dummy);
}

Vec3 Cordic::normalize(const Vec3& v) {
    float m = magnitude(v);
    if (m <= 1e-12f) {
        return Vec3{0.0f, 0.0f, 0.0f};
    }
    float inv = 1.0f / m;
    return Vec3{v.x * inv, v.y * inv, v.z * inv};
}

float Cordic::dot(const Vec3& a, const Vec3& b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

float Cordic::distance(const Vec3& a, const Vec3& b) {
    Vec3 d{a.x - b.x, a.y - b.y, a.z - b.z};
    return magnitude(d);
}

}  // namespace vccs