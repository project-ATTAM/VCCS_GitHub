// Host-side guarantee tests. Each check asserts a core architectural invariant;
// the process exits non-zero if any fail, so `make test` / `ctest` gate on them.

#include "vccs.h"
#include "vccs_default_config.h"

#include <cstdio>

namespace {

int g_failures = 0;

void check(bool condition, const char* label) {
    if (condition) {
        std::printf("  ok   %s\n", label);
    } else {
        std::printf("  FAIL %s\n", label);
        ++g_failures;
    }
}

}  // namespace

int main() {
    using namespace vccs;

    std::printf("VCCS guarantee tests\n");

    std::printf("[determinism]\n");
    {
        CoordinateGenerator a(42), b(42);
        check(a.generate("scene:alpha") == b.generate("scene:alpha"),
              "same seed + experience => same node");
        CoordinateGenerator c(7);
        check(a.generate("scene:alpha") != c.generate("scene:alpha"),
              "different seed => different node");
        // Cross-language vectors (identical to python/tests/test_vccs.py).
        check(CoordinateGenerator(42).generate("scene:alpha") ==
                  0x1B2ACBD8C10E0BBULL,
              "hash vector scene:alpha");
        check(CoordinateGenerator(0x6A6E65).generate("A") ==
                  0xD58D994CC6DAD8B3ULL,
              "hash vector A");
        check(CoordinateGenerator(7).generate("warm:motor:rise") ==
                  0x43A746B9D9EEFD07ULL,
              "hash vector warm:motor:rise");
    }

    std::printf("[bounded + sparse + non-zero]\n");
    {
        VCCS k = make_default_vccs();
        unsigned n = 0;
        const char* const* palette = default_palette(n);
        const uint32_t steps = 200000;
        for (uint32_t t = 0; t < steps; ++t) {
            k.step(palette[t % n], 0.001f, t / 10u);
        }
        check(k.cone().size() <= 512, "active cone bounded <= 512");
        check(k.committed() > 0, "memory grows (non-zero)");
        check(k.committed() < k.visited() / 100, "memory sublinear (<1%)");
        check(k.cone().size() == 512, "cone saturates at the cap");
    }

    std::printf("[guardian]\n");
    {
        Guardian g;
        g.set_energy(10.0f);
        g.set_max_rate(1.0f);
        check(!g.energy_available(11.0f), "energy budget enforced");
        check(!g.within_rate(2.0f), "rate limit enforced");
        Vec3 projected = g.project(Vec3{5.0f, 0.0f, 0.0f});
        check(projected.x <= 1.0f + 1e-6f, "projection clamps to feasible");
    }

    std::printf("[parity: flash / adaptive / generalise]\n");
    {
        vccs::VCCSConfig c;
        c.seed = 1;
        c.energy_budget = 1000.0f;
        c.max_rate = 1.0f;
        c.commit.repetition_threshold = 1;
        c.commit.commit_interval_ticks = 100;
        c.commit.commit_budget = 2;
        c.commit.adaptive = true;
        c.harvest = 1.0f;
        vccs::VCCS k(c);
        const char* pal[] = {"scene:0", "scene:1", "scene:2", "scene:3",
                             "scene:4", "scene:5", "scene:6", "scene:7"};
        for (uint32_t t = 0; t < 5000; ++t) {
            k.step(pal[t % 8], 0.001f, t);
        }
        check(k.committed() > 0, "parity: commits happen");
        check(k.memory().writes() <= 2u * (5000u / 100u + 1u),
              "parity: flash rate limit");
        check(k.predict_generalised("scene:0") != vccs::kInvalidNode,
              "parity: generalised prediction");
        check(k.guardian().energy() > 0.0f, "parity: energy harvest");
        uint8_t buf[8192];
        size_t n = k.serialize(buf, sizeof(buf));
        vccs::VCCS k2(c);
        check(n > 0 && k2.deserialize(buf, n) &&
                  k2.committed() == k.committed(),
              "parity: snapshot roundtrip");
    }

    if (g_failures == 0) {
        std::printf("\nALL GUARANTEES HOLD\n");
        return 0;
    }
    std::printf("\n%d CHECK(S) FAILED\n", g_failures);
    return 1;
}