#ifndef VCCS_PLATFORM_H
#define VCCS_PLATFORM_H

#include <stdint.h>

namespace vccs {

// Platform Abstraction Layer. Each target (host, STM32, ESP32-S3) provides these
// three symbols; the portable core never touches a HAL directly.
void     platform_init();
uint32_t platform_now_ms();   // monotonic millisecond clock
float    platform_energy();   // energy proxy in joules (0.0 if unsupported)

}  // namespace vccs

#endif  // VCCS_PLATFORM_H