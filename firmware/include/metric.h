#ifndef VCCS_METRIC_H
#define VCCS_METRIC_H

#include <ctype.h>
#include <string.h>

namespace vccs {

// Tokenise into up to `max` lowercase alphanumeric tokens (max 7 chars each).
inline int tokenize(const char* s, char out[][8], int max) {
    int n = 0;
    const char* p = s;
    while (*p != '\0' && n < max) {
        while (*p != '\0' && !isalnum(static_cast<unsigned char>(*p))) {
            ++p;
        }
        if (*p == '\0') {
            break;
        }
        int len = 0;
        while (*p != '\0' && isalnum(static_cast<unsigned char>(*p)) && len < 7) {
            out[n][len++] = static_cast<char>(tolower(static_cast<unsigned char>(*p)));
            ++p;
        }
        out[n][len] = '\0';
        ++n;
        while (*p != '\0' && isalnum(static_cast<unsigned char>(*p))) {
            ++p;
        }
    }
    return n;
}

// Jaccard similarity over token sets (a real metric, MCU-friendly).
inline float jaccard(const char* a, const char* b) {
    char A[16][8];
    char B[16][8];
    int na = tokenize(a, A, 16);
    int nb = tokenize(b, B, 16);
    if (na == 0 && nb == 0) {
        return 1.0f;
    }
    if (na == 0 || nb == 0) {
        return 0.0f;
    }
    int inter = 0;
    for (int i = 0; i < na; ++i) {
        for (int j = 0; j < nb; ++j) {
            if (strcmp(A[i], B[j]) == 0) {
                ++inter;
                break;
            }
        }
    }
    return static_cast<float>(inter) / static_cast<float>(na + nb - inter);
}

}  // namespace vccs

#endif  // VCCS_METRIC_H