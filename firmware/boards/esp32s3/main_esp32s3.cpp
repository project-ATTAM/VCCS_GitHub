// ESP32-S3 board example (Arduino + FreeRTOS).
// The portable core is unchanged. Cognition runs on core 0 at ~1 kHz; telemetry
// runs on core 1. The S3 (240 MHz, up to 512 KB SRAM, optional PSRAM) keeps the
// bounded core comfortably real-time.

#include <Arduino.h>
#include <esp_timer.h>

#include "vccs.h"
#include "vccs_default_config.h"
#include "vccs_platform.h"

namespace vccs {
void platform_init() {}
uint32_t platform_now_ms() {
    return static_cast<uint32_t>(esp_timer_get_time() / 1000);
}
float platform_energy() { return 0.0f; }
}  // namespace vccs

namespace {
vccs::VCCS& cog() {
    static vccs::VCCS k = vccs::make_default_vccs();
    return k;
}
volatile uint32_t g_committed = 0;

void cognitionTask(void*) {
    unsigned n = 0;
    const char* const* palette = vccs::default_palette(n);
    uint32_t tick = 0;
    for (;;) {
        cog().step(palette[tick % n], 0.001f, vccs::platform_now_ms());
        if ((tick++ % 50000u) == 0u) {
            g_committed = cog().committed();
        }
        vTaskDelay(1);  // ~1 kHz on the 240 MHz S3
    }
}

void telemetryTask(void*) {
    for (;;) {
        Serial.printf("[VCCS] committed=%u  cone=%u  energy=%.1fJ\n",
                      g_committed, cog().cone().size(),
                      cog().guardian().energy());
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
}  // namespace

void setup() {
    Serial.begin(115200);
    vccs::platform_init();
    (void)cog();
    xTaskCreatePinnedToCore(cognitionTask, "cog", 8192, nullptr, 1, nullptr, 0);
    xTaskCreatePinnedToCore(telemetryTask, "tel", 4096, nullptr, 1, nullptr, 1);
}

void loop() {
    vTaskDelay(pdMS_TO_TICKS(1000));
}