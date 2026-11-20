#
# HDX init / fstab files - LineageOS 23.2
# Dropped: check_prov.sh (Fire OS provisioning check, installed to /sbin which no longer exists on Android 10+),
# init.class_main.sh / init.qcom.class_core.sh (modem service starters - the Wi-Fi thor has no modem).
#
LOCAL_PATH := $(call my-dir)

define hdx_etc
include $(CLEAR_VARS)
LOCAL_MODULE       := $(1)
LOCAL_MODULE_CLASS := ETC
LOCAL_SRC_FILES    := etc/$(1)
LOCAL_MODULE_PATH  := $(2)
LOCAL_MODULE_STEM  := $(3)
include $(BUILD_PREBUILT)
endef

define hdx_bin
include $(CLEAR_VARS)
LOCAL_MODULE       := $(1)
LOCAL_MODULE_CLASS := EXECUTABLES
LOCAL_SRC_FILES    := bin/$(1)
LOCAL_VENDOR_MODULE := true
# These are shell scripts, not ELF binaries - skip the prebuilt ELF check (A16).
LOCAL_CHECK_ELF_FILES := false
include $(BUILD_PREBUILT)
endef

$(eval $(call hdx_etc,fstab.qcom,$(TARGET_OUT_VENDOR_ETC),fstab.qcom))
$(eval $(call hdx_etc,init.qcom.rc,$(TARGET_OUT_VENDOR_ETC)/init/hw,init.qcom.rc))
$(eval $(call hdx_etc,init.qcom.usb.rc,$(TARGET_OUT_VENDOR_ETC)/init/hw,init.qcom.usb.rc))
$(eval $(call hdx_etc,ueventd.qcom.rc,$(TARGET_OUT_VENDOR),ueventd.rc))
$(eval $(call hdx_etc,init.recovery.qcom.rc,$(TARGET_RECOVERY_ROOT_OUT),init.recovery.qcom.rc))
$(eval $(call hdx_bin,init.qcom.sh))
$(eval $(call hdx_bin,init.qcom.ssr.sh))
$(eval $(call hdx_bin,init.qcom.usb.sh))
