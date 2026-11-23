#
# Kindle Fire HDX (apollo/thor) common board config - LineageOS 23.2 (Android 16)
# Ported 2026-11 from cm14-hdx hdx-common (17.1) using Ultra-Legacy-Hippeastrum hammerhead 23.2 (msm8974) as template.
# Every HDX-specific value below was kept from the HDX tree; 23.2 build-system values come from hammerhead.
#
COMMON_PATH := device/amazon/hdx-common

BUILD_BROKEN_ELF_PREBUILT_PRODUCT_COPY_FILES := true
BUILD_BROKEN_USES_BUILD_COPY_HEADERS := true
BUILD_BROKEN_DUP_RULES := true
BUILD_BROKEN_VENDOR_PROPERTY_NAMESPACE := true

BOARD_VENDOR := amazon

# Bootloader / platform (APQ8074 = msm8974 family, Adreno 330)
TARGET_BOOTLOADER_BOARD_NAME := MSM8974
TARGET_NO_BOOTLOADER := true
TARGET_NO_RADIOIMAGE := true
TARGET_NO_RPC := true
TARGET_BOARD_PLATFORM := msm8974
TARGET_BOARD_PLATFORM_GPU := qcom-adreno330

# Architecture (Krait, 32-bit)
TARGET_ARCH := arm
TARGET_ARCH_VARIANT := armv7-a-neon
TARGET_CPU_ABI := armeabi-v7a
TARGET_CPU_ABI2 := armeabi
TARGET_CPU_VARIANT := krait
TARGET_CPU_VARIANT_RUNTIME := krait

# Old Amazon KitKat blobs have text relocations (bionic patch 0001 applied)
TARGET_NEEDS_PLATFORM_TEXT_RELOCATIONS := true

# Verified boot / OTA
BOARD_AVB_ENABLE := false
AB_OTA_UPDATER := false

# Kernel - HDX 3.4 kernel with Android 16 backports (kernel_hdx a16-port)
BOARD_KERNEL_BASE := 0x00000000
BOARD_KERNEL_PAGESIZE := 2048
BOARD_MKBOOTIMG_ARGS := --ramdisk_offset 0x02000000 --tags_offset 0x01e00000
BOARD_KERNEL_SEPARATED_DT := true
BOARD_KERNEL_IMAGE_NAME := zImage
BOARD_KERNEL_CMDLINE += loop.max_part=7
TARGET_KERNEL_SOURCE := kernel/amazon/hdx-common
# A16: thor_defconfig is only a 2-line VARIANT FRAGMENT (ARCH_MSM8974_THOR + SND_SOC),
# not a standalone config, and the TARGET_KERNEL_VARIANT_CONFIG merge is not applied by
# this build. So the required CONFIG_ARCH_MSM8974_THOR=y / CONFIG_SND_SOC_MSM8974_THOR=y
# are baked directly into hdx-common_defconfig (kernel a16-port) and we use that complete
# 1746-line base. (53 thor-gated files depend on THOR: battery, qpnp-charger, mdss_dsi panel...)
TARGET_KERNEL_CONFIG := hdx-common_defconfig
TARGET_KERNEL_CLANG_COMPILE := false
TARGET_KERNEL_LLVM_BINUTILS := false
TARGET_KERNEL_NO_GCC := false
TARGET_KERNEL_ADDITIONAL_FLAGS := HOSTCFLAGS="-fuse-ld=lld -Wno-unused-command-line-argument"
# Wi-Fi driver: ath6kl-3.5 (AR6004 over HSIC/USB) from device/amazon/hdx-common_compat-wireless, built against this
# kernel as an external kbuild module -> /vendor/lib/modules/wlan.ko (replaces the old Android.mk + dlkm rule,
# which 23.2's kati rejects). The flags select the AR6004/3.4-cfg80211 variant exactly as the old Android.mk did.
TARGET_KERNEL_EXT_MODULE_ROOT := device/amazon
TARGET_KERNEL_EXT_MODULES := hdx-common_compat-wireless:kbuild
TARGET_KERNEL_ADDITIONAL_FLAGS += BUILD_ATH6KL_VER_35=1 HAVE_BUS_VOTE=1 HAVE_CFG80211=0 HAVE_CFG80211_KERNEL3_4=1 HAVE_CFG80211_KERNEL3_7=0
TOP_PATH := $(realpath $(TOP))
KERNEL_TOOLCHAIN := $(TOP_PATH)/prebuilts/gcc/$(HOST_OS)-x86/arm/arm-linux-androideabi-4.9/bin
TARGET_KERNEL_CROSS_COMPILE_PREFIX := arm-linux-androideabi-

# HDX bootloader: old dtb compatibility + signature exploit (keeps the unlocked aboot booting our images)
BOARD_CUSTOM_BOOTIMG_MK := $(COMMON_PATH)/mkboot.mk
# thor's boot.img is kernelless (aboot loads the kernel separately) - boot.img = ramdisk+dt only.
# Match recovery to boot: exclude the 5.3MB kernel so recovery.img (~9.3MB) fits the 10MB recovery
# partition instead of 14.8MB. Without this, kernel(5.3MB)+ramdisk(8.7MB) overflows p18.
BOARD_EXCLUDE_KERNEL_FROM_RECOVERY_IMAGE := true
# Compress ramdisks with xz, not gzip: the OTA/releasetools recovery supports lz4/xz/gzip and
# thor's kernel decompresses gzip/bzip2/lzma - the only shared efficient format is xz (kernel
# now has CONFIG_RD_XZ). xz recovery ramdisk = ~8.3MB (vs gzip 12.6MB) so kernelless recovery.img
# (~8.9MB) fits the 10MB recovery partition. gzip was the only overlap before and was too big.
BOARD_RAMDISK_USE_XZ := true

# Partitions - NEW layout made by scripts/hdx_repart.sh (system 3.5 GiB, cache 128 MiB)
BOARD_BOOTIMAGE_PARTITION_SIZE     := 0xA00000
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 0xA00000
BOARD_SYSTEMIMAGE_PARTITION_SIZE   := 3758096384
BOARD_CACHEIMAGE_PARTITION_SIZE    := 134217728
BOARD_CACHEIMAGE_FILE_SYSTEM_TYPE  := ext4
BOARD_FLASH_BLOCK_SIZE := 131072
TARGET_USERIMAGES_USE_EXT4 := true
TARGET_USERIMAGES_USE_F2FS := true
BOARD_ROOT_EXTRA_FOLDERS := firmware persist
BOARD_USES_METADATA_PARTITION := true
TARGET_FS_CONFIG_GEN := $(COMMON_PATH)/config.fs

# Recovery
TARGET_RECOVERY_FSTAB := $(COMMON_PATH)/rootdir/etc/fstab.qcom
# A16: unquoted — embedded quotes make soong emit invalid JSON (""RGBX_8888"") in
# soong.*.extra.variables, breaking product_config.json generation.
TARGET_RECOVERY_PIXEL_FORMAT := RGBX_8888

# QCOM hardware
# BOARD_USES_QCOM_HARDWARE is NOT set (same as hammerhead 23.2): with it, LineageOS's qcom config points SurfaceFlinger
# at //hardware/qcom-caf/msm8974/display:display_intf_headers, which the legacy msm8974 display HAL doesn't provide.
# The msm8974 HALs in hardware/qcom-caf/msm8974/* are plain Android.mk keyed on TARGET_BOARD_PLATFORM.
BOARD_USES_SECURE_SERVICES := true

# Camera HAL (hardware/qcom/camera, from-source camera.msm8974.so) locates qcom display/media
# headers via these; qcom-caf msm8974 uses per-platform subdirs.
SRC_DISPLAY_HAL_DIR := hardware/qcom-caf/msm8974/display/msm8974
SRC_MEDIA_HAL_DIR := hardware/qcom-caf/msm8974/media/msm8998
# Userspace camera UAPI shim: thor's media/* kernel headers + msm_ion, with the
# newer msm8998-era camera symbols (G_SESSION_ID, user_buf_cont, etc.) spliced in,
# so the lineage-22.2 QCamera stack compiles. media-only => <linux/*> still from bionic.
TARGET_CAMERA_UAPI := device/amazon/hdx-common/camera-uapi

# Audio (WCD9320 taiko)
BOARD_USES_ALSA_AUDIO := true
AUDIO_FEATURE_ENABLED_FLUENCE := true
AUDIO_FEATURE_ENABLED_PROXY_DEVICE := true
USE_XML_AUDIO_POLICY_CONF := 1

# Bluetooth (QCA AR3002)
BOARD_HAVE_BLUETOOTH := true
BOARD_HAVE_BLUETOOTH_QCOM := true
BOARD_HAS_QCA_BT_AR3002 := true
BOARD_BLUETOOTH_BDROID_BUILDCFG_INCLUDE_DIR := $(COMMON_PATH)/bluetooth

# Graphics (Adreno 330, no Vulkan)
TARGET_USES_ION := true
TARGET_USES_VULKAN := false
NUM_FRAMEBUFFER_SURFACE_BUFFERS := 3
MAX_VIRTUAL_DISPLAY_DIMENSION := 2048
TARGET_FORCE_HWC_FOR_VIRTUAL_DISPLAYS := true
TARGET_ADDITIONAL_GRALLOC_10_USAGE_BITS := 0x02000000U
TARGET_DISABLE_POSTRENDER_CLEANUP := true
TARGET_SCREEN_DENSITY := 320

# Camera (legacy HAL1 - bring-up later)
TARGET_HAS_LEGACY_CAMERA_HAL1 := true

# Wi-Fi: Atheros AR6004 over HSIC/USB, ath6kl-3.5 compat-wireless module (wlan.ko), qcwcn userspace
BOARD_HAS_ATH_WLAN_AR6004           := true
BOARD_CONFIG_ATH6KL_USB             := true
BOARD_HAS_CFG80211_KERNEL3_4        := true
BOARD_WLAN_DEVICE                   := qcwcn
WPA_SUPPLICANT_VERSION              := VER_0_8_X
BOARD_WPA_SUPPLICANT_DRIVER         := NL80211
BOARD_WPA_SUPPLICANT_PRIVATE_LIB    := lib_driver_cmd_$(BOARD_WLAN_DEVICE)
BOARD_HOSTAPD_DRIVER                := NL80211
BOARD_HOSTAPD_PRIVATE_LIB           := lib_driver_cmd_$(BOARD_WLAN_DEVICE)
WIFI_DRIVER_FW_PATH_STA             := "sta"
WIFI_DRIVER_FW_PATH_AP              := "ap"
WIFI_DRIVER_FW_PATH_P2P             := "p2p"
WIFI_DRIVER_FW_PATH_PARAM           := "/sys/module/wlan/parameters/fwpath"
WIFI_HIDL_UNIFIED_SUPPLICANT_SERVICE_RC_ENTRY := true
# a16-port: AIDL wifi HAL builds chip modes from this flag; without it the
# requested chip mode is invalid and configureChip() fails -> no STA iface.
# AR6004 is single-radio: declare STA, and STA+AP / STA+P2P combos.
WIFI_HAL_INTERFACE_COMBINATIONS := {{{STA}, 1}, {{AP}, 1}}, {{{STA}, 1}, {{P2P}, 1}}

# Shims for old blobs
TARGET_LD_SHIM_LIBS := \
    /system/vendor/bin/ATFWD-daemon|libshim_liblog.so \
    /system/vendor/bin/ath6kl-service|libshim_liblog.so \
    /system/vendor/bin/diag_callback_client|libshim_liblog.so \
    /system/vendor/bin/diag_dci_sample|libshim_liblog.so \
    /system/vendor/bin/diag_mdlog|libshim_liblog.so \
    /system/vendor/bin/diag_socket_log|libshim_liblog.so \
    /system/vendor/bin/dun-server|libshim_liblog.so \
    /system/vendor/bin/gpsone_daemon|libshim_liblog.so \
    /system/vendor/bin/hci_qcomm_init|libshim_liblog.so \
    /system/vendor/bin/mm-qcamera-app|libshim_liblog.so \
    /system/vendor/bin/mpdecision|libshim_atomic.so:libshim_liblog.so \
    /system/vendor/bin/port-bridge|libshim_liblog.so \
    /system/vendor/bin/qcom-system-daemon|libshim_liblog.so \
    /system/vendor/bin/qmiproxy|libshim_liblog.so \
    /system/vendor/bin/qmuxd|libshim_liblog.so \
    /system/vendor/bin/qseecom_sample_client|libshim_liblog.so \
    /system/vendor/bin/qseecom_security_test|libshim_liblog.so \
    /system/vendor/bin/qseecomd|libshim_liblog.so \
    /system/vendor/bin/radish|libshim_liblog.so \
    /system/vendor/bin/rfs_access|libshim_liblog.so \
    /system/vendor/bin/sapd|libshim_liblog.so \
    /system/vendor/bin/sensors.qcom|libshim_liblog.so \
    /system/vendor/bin/ssr_diag|libshim_liblog.so \
    /system/vendor/bin/thermal-engine|libshim_liblog.so \
    /system/vendor/bin/time_daemon|libshim_liblog.so \
    /system/vendor/bin/usbhub|libshim_liblog.so \
    /system/vendor/bin/usbhub_init|libshim_liblog.so \
    /system/vendor/bin/wcnss_filter|libshim_liblog.so \
    /system/vendor/lib/hw/keystore.amzn.qcom.so|libshim_liblog.so \
    /system/vendor/lib/hw/sensors.hdx.so|libshim_liblog.so \
    /system/vendor/lib/lib-imsdpl.so|libshim_libcrypto.so \
    /system/vendor/lib/libAKM8963.so|libshim_liblog.so \
    /system/vendor/lib/libCommandSvc.so|libshim_liblog.so \
    /system/vendor/lib/libOmxAacDec.so|libshim_liblog.so \
    /system/vendor/lib/libOmxAmrwbplusDec.so|libshim_liblog.so \
    /system/vendor/lib/libOmxWmaDec.so|libshim_liblog.so \
    /system/vendor/lib/libSubSystemShutdown.so|libshim_liblog.so \
    /system/vendor/lib/libTimeService.so|libshim_liblog.so \
    /system/vendor/lib/libaivdrmclient.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_SKUAB_ST_s5k4e1_common.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_SKUAB_ST_s5k4e1_default_video.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_SKUAB_ST_s5k4e1_preview.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_ov8835_common.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_ov8835_liveshot.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_ov8835_preview.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_ov8835_snapshot.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_ov8835_video.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_ov9726_default_video.so|libshim_liblog.so \
    /system/vendor/lib/libchromatix_ov9726_preview.so|libshim_liblog.so \
    /system/vendor/lib/libcnefeatureconfig.so|libshim_liblog.so \
    /system/vendor/lib/libdiag.so|libshim_liblog.so \
    /system/vendor/lib/libgps.utils.so|libshim_liblog.so \
    /system/vendor/lib/libjpegehw.so|libshim_liblog.so \
    /system/vendor/lib/liblbs_core.so|libshim_liblog.so \
    /system/vendor/lib/libloc_api_v02.so|libshim_liblog.so \
    /system/vendor/lib/libloc_core.so|libshim_liblog.so \
    /system/vendor/lib/libloc_ds_api.so|libshim_liblog.so \
    /system/vendor/lib/libloc_eng.so|libshim_liblog.so \
    /system/vendor/lib/libloc_ext.so|libshim_liblog.so \
    /system/vendor/lib/libloc_xtra.so|libshim_liblog.so \
    /system/vendor/lib/liblocationservice.so|libshim_liblog.so \
    /system/vendor/lib/libmdmdetect.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_c2d_module.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_cpp_module.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_iface_modules.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_imglib_modules.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_isp_modules.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_pproc_modules.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_sensor_modules.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_stats_modules.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera2_vpe_module.so|libshim_liblog.so \
    /system/vendor/lib/libmmcamera_imglib.so|libshim_liblog.so \
    /system/vendor/lib/libmmgesture-bus2.so|libshim_liblog.so \
    /system/vendor/lib/libmmhttpstack.so|libshim_liblog.so \
    /system/vendor/lib/libmmiipstreammmihttp.so|libshim_liblog.so \
    /system/vendor/lib/libmmipstreamaal.so|libshim_liblog.so \
    /system/vendor/lib/libmmipstreamnetwork.so|libshim_liblog.so \
    /system/vendor/lib/libmmipstreamsourcehttp.so|libshim_liblog.so \
    /system/vendor/lib/libmmipstreamutils.so|libshim_liblog.so \
    /system/vendor/lib/libmmosal.so|libshim_liblog.so \
    /system/vendor/lib/libmmparser.so|libshim_liblog.so \
    /system/vendor/lib/libmmrtpdecoder.so|libshim_liblog.so \
    /system/vendor/lib/libmmrtpencoder.so|libshim_liblog.so \
    /system/vendor/lib/liboemcamera.so|libshim_liblog.so \
    /system/vendor/lib/libqcci_legacy.so|libshim_liblog.so \
    /system/vendor/lib/libqmi.so|libshim_liblog.so \
    /system/vendor/lib/libqmi_cci.so|libshim_liblog.so \
    /system/vendor/lib/libqmi_client_qmux.so|libshim_liblog.so \
    /system/vendor/lib/libqmi_csi.so|libshim_liblog.so \
    /system/vendor/lib/libqmi_csvt_srvc.so|libshim_liblog.so \
    /system/vendor/lib/libril-lab126qmi.so|libshim_liblog.so \
    /system/vendor/lib/libsensor1.so|libshim_liblog.so \
    /system/vendor/lib/libsensor_reg.so|libshim_liblog.so \
    /system/vendor/lib/libsubsystem_control.so|libshim_liblog.so \
    /system/vendor/lib/libthermalclient.so|libshim_liblog.so \
    /system/vendor/lib/libthermalioctl.so|libshim_liblog.so \
    /system/vendor/lib/libtime_genoff.so|libshim_liblog.so

# Power
TARGET_USES_INTERACTION_BOOST := true
TARGET_USES_NON_LEGACY_POWERHAL := true

# Dex-preopt (as hammerhead)
ifeq ($(HOST_OS),linux)
  ifneq ($(TARGET_BUILD_VARIANT),eng)
    WITH_DEXPREOPT ?= true
  endif
endif
DONT_DEXPREOPT_PREBUILTS := true
WITH_DEXPREOPT_DEBUG_INFO := false
WITH_DEXPREOPT_BOOT_IMG_AND_SYSTEM_SERVER_ONLY := true

# HIDL / VINTF
DEVICE_MANIFEST_FILE := $(COMMON_PATH)/manifest.xml
DEVICE_MATRIX_FILE := $(COMMON_PATH)/compatibility_matrix.xml

# SELinux (start permissive via cmdline; policies from sepolicy-legacy + HDX)
include device/qcom/sepolicy-legacy/sepolicy.mk
BOARD_VENDOR_SEPOLICY_DIRS += $(COMMON_PATH)/sepolicy
# a16-port: declare vendor_hal_soter (system_ext PUBLIC so it is concatenated before the
# shared lineage qcom private platform_app.te that uses it) - sepolicy-legacy never declares it.
SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS += $(COMMON_PATH)/sepolicy_system_ext
SELINUX_IGNORE_NEVERALLOWS := true

MALLOC_SVELTE := true
# (WITHOUT_CHECK_API removed: on 23.2 it drops the *.api.combined.*.latest prebuilt-API modules -> Soong errors)

-include vendor/amazon/hdx-common/BoardConfigVendor.mk

# Custom Mjolnir hammer boot animation (full-screen 1200x1920); baked into the image
TARGET_BOOTANIMATION := device/amazon/hdx-common/bootanimation/bootanimation.zip
