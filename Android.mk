#
# Kindle Fire HDX common - LineageOS 23.2
# Only the sub-directories that are ported to 23.2 are included explicitly (the old tree included every
# Android.mk underneath, incl. the old 2014 camera HAL which does not build on 23.2 - camera comes later).
#
LOCAL_PATH := $(call my-dir)

ifneq ($(filter apollo thor,$(TARGET_DEVICE)),)

include $(LOCAL_PATH)/rootdir/Android.mk \
        $(LOCAL_PATH)/hal/Android.mk \
        $(LOCAL_PATH)/libshims/Android.mk \
        $(LOCAL_PATH)/hwaddrs/Android.mk \
        $(LOCAL_PATH)/sensors/Android.mk \
        $(LOCAL_PATH)/bluetooth/libbt-vendor/Android.mk

include $(CLEAR_VARS)

# DRM firmware lives on the modem/firmware partition - link it into /vendor/firmware (kept from the HDX tree)
FIRMWARE_DXHDCP2_IMAGES := \
    dxhdcp2.b00 dxhdcp2.b01 dxhdcp2.b02 dxhdcp2.b03 dxhdcp2.mdt
FIRMWARE_DXHDCP2_SYMLINKS := $(addprefix $(TARGET_OUT_VENDOR)/firmware/,$(notdir $(FIRMWARE_DXHDCP2_IMAGES)))
$(FIRMWARE_DXHDCP2_SYMLINKS):
	@mkdir -p $(dir $@)
	@rm -rf $@
	$(hide) ln -sf /firmware/image/$(notdir $@) $@
ALL_DEFAULT_INSTALLED_MODULES += $(FIRMWARE_DXHDCP2_SYMLINKS)

# WCD9320 codec calibration is written at runtime to /data/misc/audio (kept from the HDX tree)
WCD9320_IMAGES := wcd9320_anc.bin wcd9320_mbhc.bin
WCD9320_SYMLINKS := $(addprefix $(TARGET_OUT_VENDOR)/firmware/wcd9320/,$(WCD9320_IMAGES))
$(WCD9320_SYMLINKS):
	@mkdir -p $(dir $@)
	@rm -rf $@
	tf=$(notdir $@); if [ "$$tf" = "wcd9320_mbhc.bin" ]; then tf="mbhc.bin"; fi; ln -sf /data/misc/audio/$$tf $@
ALL_DEFAULT_INSTALLED_MODULES += $(WCD9320_SYMLINKS)

# a16-port: legacy vendor blobs have DT_NEEDED "libstdc++.so" but A16 ships the
# vendor C++ runtime as libstdc++_vendor.so. Symlink so the ~120 blobs resolve
# their SONAME. (Missing symbols like lab126_log_write come from the wired shim
# libs in libshims/, not from here.)
LIBSTDCPP_VENDOR_SYMLINK := $(TARGET_OUT_VENDOR)/lib/libstdc++.so
$(LIBSTDCPP_VENDOR_SYMLINK):
	@mkdir -p $(dir $@)
	@rm -rf $@
	$(hide) ln -sf libstdc++_vendor.so $@
ALL_DEFAULT_INSTALLED_MODULES += $(LIBSTDCPP_VENDOR_SYMLINK)

# a16-port: Widevine libwvdrmengine.so DT_NEEDED libprotobuf-cpp-lite.so but A16
# installs it versioned (libprotobuf-cpp-lite-4.25.8.so). Symlink the SONAME so the
# drm@1.0 service stops aborting.
LIBPROTOBUF_VENDOR_SYMLINK := $(TARGET_OUT_VENDOR)/lib/libprotobuf-cpp-lite.so
$(LIBPROTOBUF_VENDOR_SYMLINK):
	@mkdir -p $(dir $@)
	@rm -rf $@
	$(hide) ln -sf $$(cd $(dir $@) 2>/dev/null && ls libprotobuf-cpp-lite-*.so 2>/dev/null | head -1) $@
ALL_DEFAULT_INSTALLED_MODULES += $(LIBPROTOBUF_VENDOR_SYMLINK)

endif
