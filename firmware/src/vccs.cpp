#include "vccs.h"

#include <string.h>

namespace vccs {

VCCS::VCCS(const VCCSConfig& config)
    : crystal_(config.seed),
      cone_(),
      experience_(),
      memory_(),
      guardian_(),
      known_n_(0),
      base_threshold_(config.commit.repetition_threshold),
      harvest_(config.harvest),
      previous_(kInvalidNode),
      visited_(0),
      phase_(0),
      last_from_(kInvalidNode),
      last_to_(kInvalidNode),
      has_last_edge_(false),
      has_previous_(false) {
    memory_.configure(config.commit);
    experience_.set_decay_lambda(config.commit.persistence_lambda);
    guardian_.set_energy(config.energy_budget);
    guardian_.set_max_rate(config.max_rate);
}

void VCCS::reset() {
    cone_.reset();
    experience_.reset();
    memory_.reset();
    known_n_ = 0;
    previous_ = kInvalidNode;
    visited_ = 0;
    phase_ = 0;
    has_previous_ = false;
    has_last_edge_ = false;
    base_threshold_ = memory_.policy().repetition_threshold;
}

void VCCS::remember(NodeID node, const char* experience) {
    for (uint16_t i = 0; i < known_n_; ++i) {
        if (known_[i].node == node) {
            strncpy(known_[i].exp, experience ? experience : "", 23);
            known_[i].exp[23] = '\0';
            return;
        }
    }
    uint16_t idx = known_n_;
    if (idx >= kKnownCap) {
        idx = static_cast<uint16_t>(node % kKnownCap);
    } else {
        known_n_ = static_cast<uint16_t>(idx + 1);
    }
    known_[idx].node = node;
    strncpy(known_[idx].exp, experience ? experience : "", 23);
    known_[idx].exp[23] = '\0';
}

const char* VCCS::known_exp(NodeID node) const {
    for (uint16_t i = 0; i < known_n_; ++i) {
        if (known_[i].node == node) {
            return known_[i].exp;
        }
    }
    return "";
}

void VCCS::adapt() {
    float density = static_cast<float>(experience_.probe_count()) /
                    static_cast<float>(ConsolidationBuffer::kCapacity);
    float scaled = static_cast<float>(base_threshold_) * (0.5f + density);
    int threshold = static_cast<int>(scaled);
    if (threshold < 2) {
        threshold = 2;
    }
    memory_.policy().repetition_threshold =
        static_cast<uint16_t>(threshold);
}

void VCCS::crowd_merge_similar() {
    if (memory_.size() < 2) {
        memory_.crowd_merge();
        return;
    }
    EdgeRecord* edges = memory_.begin();
    uint16_t n = memory_.size();
    uint16_t weakest = 0;
    for (uint16_t i = 1; i < n; ++i) {
        if (edges[i].confidence < edges[weakest].confidence) {
            weakest = i;
        }
    }
    const char* sa = known_exp(edges[weakest].from);
    const char* sb = known_exp(edges[weakest].to);
    float best_score = 0.3f;
    int best = -1;
    for (uint16_t i = 0; i < n; ++i) {
        if (i == weakest) {
            continue;
        }
        float score = jaccard(sa, known_exp(edges[i].from));
        float score2 = jaccard(sb, known_exp(edges[i].to));
        if (score2 > score) {
            score = score2;
        }
        if (score > best_score) {
            best_score = score;
            best = static_cast<int>(i);
        }
    }
    if (best >= 0) {
        NodeID wf = edges[weakest].from;
        NodeID wt = edges[weakest].to;
        float w = edges[best].weight + edges[weakest].weight;
        memory_.set_weight(edges[best].from, edges[best].to, w);
        memory_.remove_edge(wf, wt);
        return;
    }
    memory_.crowd_merge();
}

void VCCS::consolidate(NodeID previous, NodeID current, float cost,
                       uint32_t tick) {
    if (previous == kInvalidNode || current == kInvalidNode) {
        return;
    }
    experience_.observe(previous, current, cost, tick);
}

NodeID VCCS::step(const char* experience, float energy_cost, uint32_t now_ms) {
    if (energy_cost > 0.0f) {
        ++phase_;
        if (harvest_ > 0.0f) {
            guardian_.add_energy(harvest_);
        }
        if (memory_.policy().adaptive && (visited_ % 500u) == 0u) {
            adapt();
        }
    }

    NodeID coord = crystal_.generate(experience);
    cone_.update(coord);
    ++visited_;
    remember(coord, experience);

    if (has_previous_ && energy_cost > 0.0f) {
        consolidate(previous_, coord, energy_cost, phase_);
    }

    if (has_previous_) {
        if (memory_.full() && memory_.policy().crowding) {
            crowd_merge_similar();
        }
        EdgeCandidate candidate;
        if (experience_.find(previous_, coord, candidate) &&
            !memory_.contains(candidate.from, candidate.to)) {
            if (memory_.should_commit(candidate, now_ms, 0.02f, guardian_)) {
                if (memory_.commit(candidate, phase_)) {
                    last_from_ = candidate.from;
                    last_to_ = candidate.to;
                    has_last_edge_ = true;
                }
            }
        }
    }

    previous_ = coord;
    has_previous_ = true;
    if (energy_cost > 0.0f) {
        guardian_.spend(energy_cost);
    }
    return coord;
}

void VCCS::feedback(bool success) {
    if (!has_last_edge_) {
        return;
    }
    memory_.feedback(last_from_, last_to_, success);
}

NodeID VCCS::predict(const char* experience) const {
    NodeID node = crystal_.generate(experience);
    const EdgeRecord* edges = memory_.begin();
    uint16_t n = memory_.size();
    NodeID best = kInvalidNode;
    float best_weight = -1.0f;
    for (uint16_t i = 0; i < n; ++i) {
        if (edges[i].from == node && edges[i].weight > best_weight) {
            best_weight = edges[i].weight;
            best = edges[i].to;
        }
    }
    return best;
}

NodeID VCCS::predict_generalised(const char* experience) const {
    NodeID exact = predict(experience);
    if (exact != kInvalidNode) {
        return exact;
    }
    float best = 0.3f;
    NodeID best_node = kInvalidNode;
    for (uint16_t i = 0; i < known_n_; ++i) {
        float score = jaccard(experience, known_[i].exp);
        if (score > best) {
            best = score;
            best_node = known_[i].node;
        }
    }
    if (best_node != kInvalidNode) {
        return predict(known_exp(best_node));
    }
    return kInvalidNode;
}

size_t VCCS::serialize(uint8_t* buf, size_t cap) const {
    if (buf == nullptr || cap < 64) {
        return 0;
    }
    size_t o = 0;
    auto put = [&](const void* p, size_t n) -> bool {
        if (o + n > cap) {
            return false;
        }
        memcpy(buf + o, p, n);
        o += n;
        return true;
    };
    uint32_t magic = kSnapMagic;
    uint16_t ver = kSnapVersion;
    uint64_t seed = crystal_.seed_value();
    uint32_t phase = phase_;
    uint32_t visited = visited_;
    float energy = guardian_.energy();
    float harvest = harvest_;
    uint16_t known_n = known_n_;
    uint16_t cone_n = cone_.size();
    uint16_t edge_n = memory_.size();
    uint8_t flags = static_cast<uint8_t>((has_previous_ ? 1u : 0u) |
                                         (has_last_edge_ ? 2u : 0u));
    if (!put(&magic, 4) || !put(&ver, 2) || !put(&seed, 8) ||
        !put(&phase, 4) || !put(&visited, 4) || !put(&energy, 4) ||
        !put(&harvest, 4) || !put(&known_n, 2) || !put(&cone_n, 2) ||
        !put(&edge_n, 2) || !put(&flags, 1)) {
        return 0;
    }
    for (uint16_t i = 0; i < cone_n; ++i) {
        NodeID id = cone_.at(i);
        if (!put(&id, 8)) {
            return 0;
        }
    }
    const EdgeRecord* edges = memory_.begin();
    for (uint16_t i = 0; i < edge_n; ++i) {
        const EdgeRecord& r = edges[i];
        if (!put(&r.from, 8) || !put(&r.to, 8) || !put(&r.stable_cost, 4) ||
            !put(&r.confidence, 4) || !put(&r.weight, 4)) {
            return 0;
        }
    }
    NodeID prev = previous_;
    NodeID lf = last_from_;
    NodeID lt = last_to_;
    if (!put(&prev, 8) || !put(&lf, 8) || !put(&lt, 8)) {
        return 0;
    }
    for (uint16_t i = 0; i < known_n; ++i) {
        if (!put(&known_[i].node, 8) || !put(known_[i].exp, 24)) {
            return 0;
        }
    }
    return o;
}

bool VCCS::deserialize(const uint8_t* buf, size_t len) {
    if (buf == nullptr || len < 64) {
        return false;
    }
    size_t o = 0;
    auto get = [&](void* p, size_t n) -> bool {
        if (o + n > len) {
            return false;
        }
        memcpy(p, buf + o, n);
        o += n;
        return true;
    };
    uint32_t magic = 0;
    uint16_t ver = 0;
    if (!get(&magic, 4) || magic != kSnapMagic) {
        return false;
    }
    if (!get(&ver, 2) || ver != kSnapVersion) {
        return false;
    }
    uint64_t seed = 0;
    uint32_t phase = 0, visited = 0;
    float energy = 0.0f, harvest = 0.0f;
    uint16_t known_n = 0, cone_n = 0, edge_n = 0;
    uint8_t flags = 0;
    if (!get(&seed, 8) || !get(&phase, 4) || !get(&visited, 4) ||
        !get(&energy, 4) || !get(&harvest, 4) || !get(&known_n, 2) ||
        !get(&cone_n, 2) || !get(&edge_n, 2) || !get(&flags, 1)) {
        return false;
    }
    crystal_.seed(seed);
    phase_ = phase;
    visited_ = visited;
    harvest_ = harvest;
    guardian_.set_energy(energy);
    cone_.reset();
    for (uint16_t i = 0; i < cone_n; ++i) {
        NodeID id = 0;
        if (!get(&id, 8)) {
            return false;
        }
        cone_.update(id);
    }
    memory_.reset();
    for (uint16_t i = 0; i < edge_n; ++i) {
        EdgeRecord r;
        if (!get(&r.from, 8) || !get(&r.to, 8) || !get(&r.stable_cost, 4) ||
            !get(&r.confidence, 4) || !get(&r.weight, 4)) {
            return false;
        }
        r.flags = 0;
        r.merged = 1;
        memory_.load_record(r);
    }
    NodeID prev = 0, lf = 0, lt = 0;
    if (!get(&prev, 8) || !get(&lf, 8) || !get(&lt, 8)) {
        return false;
    }
    previous_ = prev;
    last_from_ = lf;
    last_to_ = lt;
    has_previous_ = (flags & 1u) != 0;
    has_last_edge_ = (flags & 2u) != 0;
    known_n_ = 0;
    for (uint16_t i = 0; i < known_n; ++i) {
        KnownEntry e;
        if (!get(&e.node, 8) || !get(e.exp, 24)) {
            return false;
        }
        e.exp[23] = '\0';
        if (known_n_ < kKnownCap) {
            known_[known_n_++] = e;
        }
    }
    return true;
}

}  // namespace vccs