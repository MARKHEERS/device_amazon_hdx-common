#
# Kindle Fire HDX common product config - LineageOS 23.2 (Android 16)
# HDX hardware lists kept from cm14-hdx hdx-common; 23.2 HAL set modelled on hammerhead 23.2 (same msm8974 family).
# Dropped vs the old tree (no such hardware on HDX Wi-Fi models / gone in 23.2): rild/libril, NFC, telephony xmls,
# Snap (not in 23.2), wcnss_service (HDX Wi-Fi is Atheros AR6004, not WCNSS/prima).
#
COMMON_PATH := device/amazon/hdx-common

# qcwcn Wi-Fi vendor HAL (libwifi-hal-qcom) - the same userspace the HDX used on LOS 16 with the ath6kl driver
# (QCA vendor nl80211 commands just return "not supported" on ath6kl, which the framework tolerates).
PRODUCT_SOONG_NAMESPACES += \
    $(COMMON_PATH) \
    hardware/qcom-caf/wlan \
    hardware/qcom-caf/wlan/qcwcn

$(call inherit-product-if-exists, vendor/amazon/hdx-common/hdx-common-vendor.mk)

# Overlays
DEVICE_PACKAGE_OVERLAYS += $(COMMON_PATH)/overlay
PRODUCT_ENFORCE_RRO_TARGETS := *

PRODUCT_AAPT_CONFIG := normal
PRODUCT_AAPT_PREF_CONFIG := xhdpi
PRODUCT_CHARACTERISTICS := tablet,nosdcard

# Permissions (HDX hardware only)
PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/android.software.secure_lock_screen.xml:system/etc/permissions/android.software.secure_lock_screen.xml \
    $(COMMON_PATH)/amazon_tablet_core_hardware.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/tablet_core_hardware.xml \
    frameworks/native/data/etc/android.hardware.audio.low_latency.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.audio.low_latency.xml \
    frameworks/native/data/etc/android.hardware.camera.front.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.camera.front.xml \
    frameworks/native/data/etc/android.hardware.wifi.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.wifi.xml \
    frameworks/native/data/etc/android.hardware.wifi.direct.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.wifi.direct.xml \
    frameworks/native/data/etc/android.hardware.sensor.accelerometer.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.accelerometer.xml \
    frameworks/native/data/etc/android.hardware.sensor.light.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.light.xml \
    frameworks/native/data/etc/android.hardware.sensor.gyroscope.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.gyroscope.xml \
    frameworks/native/data/etc/android.hardware.touchscreen.multitouch.jazzhand.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.touchscreen.multitouch.jazzhand.xml \
    frameworks/native/data/etc/android.hardware.usb.accessory.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.usb.accessory.xml \
    frameworks/native/data/etc/android.hardware.usb.host.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.usb.host.xml \
    frameworks/native/data/etc/android.hardware.bluetooth_le.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.bluetooth_le.xml \
    frameworks/native/data/etc/android.software.midi.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.software.midi.xml

# Ramdisk / init (HDX scripts)
PRODUCT_PACKAGES += \
    fstab.qcom \
    init.qcom.rc \
    init.qcom.usb.rc \
    init.qcom.sh \
    init.qcom.usb.sh \
    ueventd.qcom.rc \
    init.recovery.qcom.rc

# Android 16 first-stage init reads /fstab.qcom from the boot ramdisk to mount /system (fstab "first_stage_mount")
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/rootdir/etc/fstab.qcom:$(TARGET_COPY_OUT_RAMDISK)/fstab.qcom

# Audio (WCD9320)
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/audio/acdb/MTP_Bluetooth_cal.acdb:$(TARGET_COPY_OUT_VENDOR)/etc/acdbdata/MTP/MTP_Bluetooth_cal.acdb \
    $(COMMON_PATH)/audio/acdb/MTP_General_cal.acdb:$(TARGET_COPY_OUT_VENDOR)/etc/acdbdata/MTP/MTP_General_cal.acdb \
    $(COMMON_PATH)/audio/acdb/MTP_Global_cal.acdb:$(TARGET_COPY_OUT_VENDOR)/etc/acdbdata/MTP/MTP_Global_cal.acdb \
    $(COMMON_PATH)/audio/acdb/MTP_Handset_cal.acdb:$(TARGET_COPY_OUT_VENDOR)/etc/acdbdata/MTP/MTP_Handset_cal.acdb \
    $(COMMON_PATH)/audio/acdb/MTP_Hdmi_cal.acdb:$(TARGET_COPY_OUT_VENDOR)/etc/acdbdata/MTP/MTP_Hdmi_cal.acdb \
    $(COMMON_PATH)/audio/acdb/MTP_Headset_cal.acdb:$(TARGET_COPY_OUT_VENDOR)/etc/acdbdata/MTP/MTP_Headset_cal.acdb \
    $(COMMON_PATH)/audio/acdb/MTP_Speaker_cal.acdb:$(TARGET_COPY_OUT_VENDOR)/etc/acdbdata/MTP/MTP_Speaker_cal.acdb \
    frameworks/av/services/audiopolicy/config/bluetooth_audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/bluetooth_audio_policy_configuration.xml \
    frameworks/av/services/audiopolicy/config/r_submix_audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/r_submix_audio_policy_configuration.xml \
    frameworks/av/services/audiopolicy/config/usb_audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/usb_audio_policy_configuration.xml \
    frameworks/av/services/audiopolicy/config/default_volume_tables.xml:$(TARGET_COPY_OUT_VENDOR)/etc/default_volume_tables.xml \
    frameworks/av/services/audiopolicy/config/audio_policy_volumes.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_policy_volumes.xml \
    $(COMMON_PATH)/audio/audio_effects.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_effects.xml \
    $(COMMON_PATH)/audio/audio_platform_info.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_platform_info.xml \
    $(COMMON_PATH)/audio/audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_policy_configuration.xml \
    $(COMMON_PATH)/audio/mixer_paths.xml:$(TARGET_COPY_OUT_VENDOR)/etc/mixer_paths.xml

PRODUCT_PACKAGES += \
    android.hardware.audio@7.1-impl \
    android.hardware.audio.service.hdx \
    android.hardware.audio.effect@7.0-impl \
    audio.primary.msm8974 \
    audio.usb.default \
    audio.r_submix.default \
    audio.bluetooth.default \
    android.hardware.bluetooth.audio@2.0-impl \
    libaudio-resampler \
    libaudioroute \
    libqcomvisualizer \
    libqcompostprocbundle \
    tinymix

# Bluetooth (QCA AR3002, HDX libbt-vendor)
PRODUCT_PACKAGES += \
    android.hardware.bluetooth@1.0-impl \
    android.hardware.bluetooth@1.0-service \
    libbt-vendor \
    hwaddrs

# Media (OMX, msm8974 media HAL)
PRODUCT_COPY_FILES += \
    frameworks/av/media/libstagefright/data/media_codecs_google_audio.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_google_audio.xml \
    frameworks/av/media/libstagefright/data/media_codecs_google_telephony.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_google_telephony.xml \
    frameworks/av/media/libstagefright/data/media_codecs_google_video_le.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_google_video_le.xml \
    $(COMMON_PATH)/media/media_codecs.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs.xml \
    $(COMMON_PATH)/media/media_codecs_performance.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_performance.xml \
    $(COMMON_PATH)/media/media_profiles_V1_0.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_profiles_V1_0.xml

PRODUCT_PACKAGES += \
    libc2dcolorconvert \
    libstagefrighthw \
    libOmxCore \
    libmm-omxcore \
    libOmxVdec \
    libOmxVenc

PRODUCT_PROPERTY_OVERRIDES += \
    debug.stagefright.omx_default_rank=0

# Keymaps (HDX touch/keys)
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/keymap/amazon_touch.idc:$(TARGET_COPY_OUT_VENDOR)/usr/idc/amazon_touch.idc \
    $(COMMON_PATH)/keymap/atmel_mxt_ts.kl:$(TARGET_COPY_OUT_VENDOR)/usr/keylayout/atmel_mxt_ts.kl \
    $(COMMON_PATH)/keymap/gpio-keys.kl:$(TARGET_COPY_OUT_VENDOR)/usr/keylayout/gpio-keys.kl \
    $(COMMON_PATH)/keymap/msm8974-taiko-tablet-snd-card_JACK.kl:$(TARGET_COPY_OUT_VENDOR)/usr/keylayout/msm8974-taiko-tablet-snd-card_JACK.kl \
    $(COMMON_PATH)/keymap/synaptics_rmi4_i2c.kl:$(TARGET_COPY_OUT_VENDOR)/usr/keylayout/synaptics_rmi4_i2c.kl \
    $(COMMON_PATH)/keymap/Vendor_1949_Product_0402.kl:$(TARGET_COPY_OUT_VENDOR)/usr/keylayout/Vendor_1949_Product_0402.kl

# Graphics (Adreno 330 / msm8974 display HAL)
PRODUCT_PACKAGES += \
    android.hardware.graphics.allocator@2.0-impl \
    android.hardware.graphics.allocator@2.0-service \
    android.hardware.graphics.composer@2.1-service \
    android.hardware.graphics.mapper@2.0-impl-2.1 \
    android.hardware.memtrack@1.0-impl \
    gralloc.msm8974 \
    hwcomposer.msm8974 \
    memtrack.msm8974 \
    libqdutils \
    libqdMetaData \
    libui.vendor \
    disable_configstore

PRODUCT_PROPERTY_OVERRIDES += \
    ro.opengles.version=196608 \
    ro.hardware.egl=adreno \
    debug.hwui.renderer=opengl \
    debug.hwui.use_buffer_age=false \
    debug.sf.disable_backpressure=1 \
    debug.sf.latch_unsignaled=0 \
    persist.hwc.mdpcomp.enable=true \
    persist.sys.sf.disable_blurs=1 \
    ro.sf.blurs_are_expensive=1 \
    ro.surface_flinger.supports_background_blur=0 \
    ro.surface_flinger.max_frame_buffer_acquired_buffers=3 \
    ro.surface_flinger.force_hwc_copy_for_virtual_displays=true \
    ro.surface_flinger.max_virtual_display_dimension=2048 \
    ro.surface_flinger.start_graphics_allocator_service=true \
    ro.surface_flinger.has_wide_color_display=false \
    ro.surface_flinger.has_HDR_display=false

# RenderScript
PRODUCT_PACKAGES += \
    android.hardware.renderscript@1.0-impl

# GPS: NOT built. The Kindle Fire HDX 7 Wi-Fi model (thor) has no GPS receiver (only the 4G/LTE models had A-GPS);
# gps.msm8974/libgps.utils also no longer exist in the 23.2 tree. sec_config is still needed (IPC security).
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/configs/etc/sec_config:$(TARGET_COPY_OUT_VENDOR)/etc/sec_config

# Sensors
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/sensors/sensor_def_qcomdev.conf:$(TARGET_COPY_OUT_VENDOR)/etc/sensor_def_qcomdev.conf
PRODUCT_PACKAGES += \
    android.hardware.sensors@1.0-impl

# Wi-Fi: AR6004 / ath6kl (wlan.ko from hdx-common_compat-wireless) + firmware
PRODUCT_PACKAGES += \
    android.hardware.wifi-service-lazy \
    libwpa_client \
    hostapd \
    wificond \
    wpa_supplicant \
    wpa_supplicant.conf
# (wlan.ko is built by the kernel build: TARGET_KERNEL_EXT_MODULES in BoardConfigCommon.mk)
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/wifi/bdata.bin:$(TARGET_COPY_OUT_VENDOR)/firmware/ath6k/AR6004/hw3.0/bdata.bin \
    $(COMMON_PATH)/wifi/fw.ram.bin:$(TARGET_COPY_OUT_VENDOR)/firmware/ath6k/AR6004/hw3.0/fw.ram.bin \
    $(COMMON_PATH)/wifi/wpa_supplicant_overlay.conf:$(TARGET_COPY_OUT_VENDOR)/etc/wifi/wpa_supplicant_overlay.conf \
    $(COMMON_PATH)/wifi/p2p_supplicant_overlay.conf:$(TARGET_COPY_OUT_VENDOR)/etc/wifi/p2p_supplicant_overlay.conf
# AR6004 firmware 3.5.0.574 crashes on Hotspot 2.0 GAS frames (ANQP / icon queries to Passpoint APs) - proven on
# LOS 16 2026-11-19. The Wi-Fi module patch (patches/packages_modules_Wifi) sends none when this is true.
PRODUCT_PROPERTY_OVERRIDES += \
    wifi.interface=wlan0 \
    ro.wifi.disable_hs20_gas=true \
    persist.vendor.hdx.wifi_watchdog=1
# Fallback firmware-crash watchdog (userdebug; see wifi/ath6kl_watchdog.sh)
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/wifi/ath6kl_watchdog.sh:$(TARGET_COPY_OUT_VENDOR)/bin/ath6kl_watchdog.sh \
    $(COMMON_PATH)/wifi/ath6kl_watchdog.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/ath6kl_watchdog.rc

# Light (backlight), power, health, usb, keymaster, gatekeeper, drm
PRODUCT_PACKAGES += \
    android.hardware.light-service.hdx \
    android.hardware.power-service.hdx \
    android.hardware.power.stats-service.example \
    libpower.vendor \
    android.hardware.health-service.example \
    android.hardware.health-service.example_recovery \
    android.hardware.usb@1.3-service.basic \
    android.hardware.keymaster@4.1-service \
    android.hardware.gatekeeper@1.0-service.software \
    android.hardware.drm-service.clearkey \
    com.android.future.usb.accessory

# a16-port: Widevine libwvdrmengine.so (Nougat 2016 blob) is ABI-locked to protobuf
# 3.0.0-beta3 (needs 46 symbols incl. void-arg CodedInputStream::ReadTagFallback(),
# StringTypeHandlerBase::New/Delete, RepeatedPtrFieldBase::Swap, empty_string_) that
# A16's protobuf 4.25.8 AND the VNDK v27/v28/v29 compat prebuilts (all protobuf
# ~3.1-3.9) dropped. A forwarding shim is unsafe (the blob allocates
# RepeatedPtrFieldBase itself, 3.0.0 layout). We ship the genuine Android 7.0 (API 24)
# /system/lib/libprotobuf-cpp-lite.so (md5 57fee2ff, exports all 46 symbols) and
# override the vendor libprotobuf-cpp-lite.so via PRODUCT_COPY_FILES (make-level, wins
# over the source's 4.25.8 symlink with an "overriding commands" warning, same pattern
# as the camera blobs). A soong prebuilt/vendorcompat module instead dupbuild-errors
# against the source vendor variant's unversioned symlink. Only libwvdrmengine links
# vendor libprotobuf-cpp-lite.so, so this era-matched copy affects nothing else.
PRODUCT_COPY_FILES += \
    vendor/amazon/hdx-common/proprietary/vendor/lib/libprotobuf-cpp-lite.so:system/vendor/lib/libprotobuf-cpp-lite.so
# Drop LineageOS base's VNDK-v29 libprotobuf-cpp-lite-vendorcompat (vendor/lineage/config/
# common.mk): its unversioned vendor libprotobuf-cpp-lite.so soong-install dupbuild-errors
# against the source vendor variant (pulled by vendor test/emulator modules). We don't need
# it — the PRODUCT_COPY_FILES above already overrides the shipped vendor lib with the Nougat
# protobuf. (libprotobuf-cpp-full-vendorcompat is left intact.)
PRODUCT_PACKAGES_REMOVE += libprotobuf-cpp-lite-vendorcompat

# a16-port: Widevine L3. The modern single-process libwvhidl blob is ARMv8-only and SIGILLs
# on thor's ARMv7 Krait, so we keep thor's NATIVE ARMv7 libwvdrmengine (in /vendor/lib/mediadrm,
# shipped via proprietary-files) and serve it through a BINDERIZED-ONLY drm@1.0 widevine service
# (hardware/interfaces/drm/1.0/default/service_widevine.cpp). Because no passthrough
# android.hardware.drm@1.0-impl.so is installed, media.swcodec can't spin up its own in-process
# CryptoPlugin -> DrmPlugin (keys) and CryptoPlugin (decrypt) share the one process-wide WVCdm
# singleton -> fixes the two-CDM "unable to find session" decrypt failure. (manifest.xml declares
# drm@1.0 hwbinder widevine for both IDrmFactory and ICryptoFactory.)
PRODUCT_PACKAGES += \
    android.hardware.drm@1.0-service.widevine

# Audio ACDB path fix: symlink /system/etc/acdbdata -> /vendor/etc/acdbdata so the
# legacy libacdbloader.so (hardcoded /etc/acdbdata) finds the cal files and ACDB
# initializes -> fixes silent mic recording + uncalibrated playback. (module in Android.bp)
PRODUCT_PACKAGES += \
    acdbdata_symlink

# Net / misc
PRODUCT_PACKAGES += \
    netutils-wrapper-1.0 \
    libnetutils.vendor \
    libstdc++_vendor \
    e2fsck \
    libion

# Old-blob shims (HDX): atomic (mpdecision), liblog (lab126_log_write/__vitals_log_print -
# dozens of vendor blobs incl. sensors.hdx.so + libsensor1/libdiag), libcrypto (SSL_ctrl - ims).
# Wired to specific blobs via TARGET_LD_SHIM_LIBS in BoardConfigCommon.mk.
PRODUCT_PACKAGES += \
    libshim_atomic \
    libshim_liblog \
    libshim_libcrypto

# DTB tool for the separate dt.img (host tool)
PRODUCT_HOST_PACKAGES += \
    dtbToolLineage

# Seccomp
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/seccomp/mediacodec.policy:$(TARGET_COPY_OUT_VENDOR)/etc/seccomp_policy/mediacodec.policy

# Properties
-include $(COMMON_PATH)/system_prop.mk
PRODUCT_PROPERTY_OVERRIDES += \
    ro.soc.manufacturer=Qualcomm \
    ro.soc.model=APQ8074 \
    persist.sys.binary_xml=false \
    ro.hw_timeout_multiplier=4 \
    dalvik.vm.dex2oat64.enabled=false

PRODUCT_DISABLE_SCUDO := true
PRODUCT_ENFORCE_VINTF_MANIFEST_OVERRIDE := true
PRODUCT_BROKEN_VERIFY_USES_LIBRARIES := true

# 2 GB RAM tablet
$(call inherit-product, frameworks/native/build/tablet-7in-xhdpi-2048-dalvik-heap.mk)

# Launched with KitKat (Fire OS 4), non-A/B
$(call inherit-product, $(SRC_TARGET_DIR)/product/product_launched_with_k.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/non_ab_device.mk)

# Camera: binderized provider@2.4 loads the STOCK HAL1 camera.msm8974.so (QCamera2/HAL1-only,
# 2014 FireOS blob md5 5be8e6ae). The from-source QCamera2/HAL (HAL1+HAL3) instantiates
# QCamera3HWI which HANGS the 2014 mm-camera daemon handshake, so it is no longer built. The whole
# 2014 mm-camera userspace is shipped stock (see PRODUCT_COPY_FILES below) so it is ABI-consistent.
# liboemcamera is the no-flash-patched blob; libcamera_client is the CameraParameters vendor shim
# (camera_shim); linker textrel + camera.device@1.0 patches are committed in-tree.
PRODUCT_PACKAGES += \
    android.hardware.camera.provider@2.4-service \
    android.hardware.camera.provider@2.4-impl \
    libcamera_client_hdxshim

# Full STOCK 2014 mm-camera userspace. The stock HAL1 camera.msm8974 (5be8e6ae) is ABI-incompatible
# with the A16-rebuilt (from-source) interface libs: camera_open() SIGSEGVs (null write) in
# libmmcamera_interface when the stock HAL calls it. So ship the matching 2014 stock interface/jpeg/
# qomx blobs too (the daemon, libmmcamera2_* and faceproc are already stock). These PRODUCT_COPY_FILES
# override the from-source modules at install. libcamera_client_hdxshim = CameraParameters vendor shim
# the stock HAL dlopens.
PRODUCT_COPY_FILES += \
    vendor/amazon/hdx-common/proprietary/vendor/lib/hw/camera.msm8974.so:system/vendor/lib/hw/camera.msm8974.so \
    vendor/amazon/hdx-common/proprietary/vendor/lib/libmmcamera_interface.so:system/vendor/lib/libmmcamera_interface.so \
    vendor/amazon/hdx-common/proprietary/vendor/lib/libmmjpeg_interface.so:system/vendor/lib/libmmjpeg_interface.so \
    vendor/amazon/hdx-common/proprietary/vendor/lib/libqomx_core.so:system/vendor/lib/libqomx_core.so




# thor: LineageOS 16 style root access (su daemon + Developer options menu)
PRODUCT_PACKAGES += \
    su \
    ThorTweaks \
    OpenCamera

# thor: Google apps baked in ONLY for private "for us" builds (WITH_GAPPS=true). Public release ships none.
ifeq ($(WITH_GAPPS),true)
-include vendor/gapps/gapps.mk
endif

# thor: OpenCamera is the camera app; drop the LineageOS Aperture app so it doesn't ship a dead stub icon
PRODUCT_PACKAGES_REMOVE += \
    Aperture

# thor: the 3.4 kernel cannot mount cpuset the way init asks (unknown option cpuset_v2_mode). Marking it
# Optional lets init's stock CgroupSetup() run to the end (it then creates /sys/fs/cgroup/apps + system
# itself). See CGROUP_FIX_PLAN.md.
PRODUCT_COPY_FILES += \
    $(COMMON_PATH)/configs/cgroups.json:$(TARGET_COPY_OUT_VENDOR)/etc/cgroups.json

