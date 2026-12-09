/*
 * AIDL Health HAL service for Kindle Fire HDX 7 (thor).
 * Uses the AOSP default BatteryMonitor — no device-specific board config
 * needed; the bq27x41 fuel gauge exposes standard power_supply sysfs.
 */
#include <android-base/logging.h>
#include <android/binder_interface_utils.h>
#include <health-impl/Health.h>
#include <health/utils.h>

using aidl::android::hardware::health::HalHealthLoop;
using aidl::android::hardware::health::Health;

static constexpr const char* gInstanceName = "default";

int main() {
    auto config = std::make_unique<healthd_config>();
    ::android::hardware::health::InitHealthdConfig(config.get());

    auto binder = ndk::SharedRefBase::make<Health>(gInstanceName, std::move(config));
    if (binder == nullptr) {
        LOG(ERROR) << "Failed to create Health AIDL instance";
        return EXIT_FAILURE;
    }

    LOG(INFO) << "Health AIDL HAL (thor) starting...";

    auto hal_health_loop = std::make_shared<HalHealthLoop>(binder, binder);
    return hal_health_loop->StartLoop();
}
