#include "coordinate.h"

namespace vccs {

NodeID CoordinateGenerator::generate(const char* experience) const {
    uint64_t h = 0xCBF29CE484222325ULL ^ seed_;
    if (experience != nullptr) {
        for (const char* p = experience; *p != '\0'; ++p) {
            h ^= static_cast<unsigned char>(*p);
            h *= 0x100000001B3ULL;
        }
    }
    return h;
}

bool CoordinateGenerator::deterministic(uint64_t seed,
                                        const char* experience) {
    CoordinateGenerator a(seed);
    CoordinateGenerator b(seed);
    return a.generate(experience) == b.generate(experience);
}

}  // namespace vccs