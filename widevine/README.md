# Widevine L3 (modern libwvhidl HIDL stack) — thor a16-port

Replaces the generic `android.hardware.drm@1.0` passthrough (which created **two**
separate `WVCdm` instances — one for DrmPlugin/keys, one for CryptoPlugin/decrypt —
causing "unable to find session" / error 176 / PIPELINE_ERROR_DECODE on every
decrypt). The modern `libwvhidl` service registers **both** IDrmFactory and
ICryptoFactory (widevine instance, v1.0–1.3) in **one process** backed by **one
shared WVCdm singleton**, so keys and decrypt use the same session.

## Files

| file | origin |
|------|--------|
| `libwvhidl.so` | Redmi 9A "dandelion" (Xiaomi MT6765, Android 11, **32-bit armv7**), repo `github.com/Redmi-MT6765/vendor_xiaomi_dandelion` branch `lineage-18.1`, `proprietary/vendor/lib/libwvhidl.so` (md5 of donor original `1fbb751ca9cc70086734c8f1f83ed73b`). **patchelf'd** — see below. |
| `android.hardware.drm@1.3-service.widevine` | same donor, `proprietary/vendor/bin/hw/` (32-bit ARM). |
| `shim/cbs_shim.c` | our 1-symbol shim (see below). |
| `android.hardware.drm@1.3-service.widevine.rc` | our init rc (registers ICrypto/IDrmFactory widevine 1.0–1.3). |

## CBS_init shim (why `libwvcbsshim`)

The 2020 donor `libwvhidl` imports `CBS_init` from libcrypto. Android 16's BoringSSL
made the CBS ("crypto byte string") accessors **static-inline**, so modern
`/vendor/lib/libcrypto.so` no longer EXPORTS `CBS_init` — the only one of the 36
crypto symbols libwvhidl needs that is missing (verified by symbol diff vs the
device libcrypto). `CBS` is a stable `{ const uint8_t *data; size_t len; }` view, so
`shim/cbs_shim.c` re-provides the canonical `CBS_init` and nothing else. Every other
crypto symbol still resolves against the real libcrypto.

The prebuilt `libwvhidl.so` here was patched to load the shim:

    patchelf --add-needed libwvcbsshim.so libwvhidl.so

(apply once if the donor blob is ever re-fetched; the copy committed here is already
patched.)

## No liboemcrypto.so

Deliberately absent — libwvhidl falls back to its built-in **software L3**
("liboemcrypto.so is version ... Falling Back to L3" / "Could not initialize L1.
Falling Back to L3"). thor has no usable Widevine TEE, so L1 is not attainable; L3
(SD, ~480p) is the ceiling.

## protobuf

libwvhidl needs the **versioned** `libprotobuf-cpp-lite-3.9.1.so` (distinct from the
unversioned vendor protobuf). Provided by the Lineage tree module
`libprotobuf-cpp-lite-3.9.1-vendorcompat` (`hardware/lineage/compat/libprotobuf/arm`)
— depended on, not duplicated.

## Soong (why prebuilt modules, not PRODUCT_COPY_FILES)

A bare PRODUCT_COPY_FILES service can't link: the vendor linker namespace only
searches `/vendor/lib`, and the `android.hardware.drm@1.x.so` HIDL interface libs
would only exist in `/system/lib`. The `cc_prebuilt_*` modules (vendor:true +
shared_libs) pull the **vendor** variants of those interface libs into `/vendor/lib`.
