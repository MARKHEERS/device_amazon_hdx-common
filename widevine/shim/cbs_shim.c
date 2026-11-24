// Minimal ABI shim for the one BoringSSL symbol the 2020 donor libwvhidl.so
// imports that Android 16's modern libcrypto no longer EXPORTS (CBS_init became a
// static-inline in newer BoringSSL). The CBS ("crypto byte string") object is a
// stable two-field view — { const uint8_t *data; size_t len; } — unchanged in
// BoringSSL for a decade, so re-providing CBS_init with the canonical body is
// ABI-safe. Every other crypto symbol libwvhidl needs still resolves against the
// real /vendor/lib/libcrypto.so; this lib exports CBS_init and nothing else.

#include <stddef.h>
#include <stdint.h>

struct cbs_st {
    const uint8_t *data;
    size_t len;
};
typedef struct cbs_st CBS;

__attribute__((visibility("default")))
void CBS_init(CBS *cbs, const uint8_t *data, size_t len) {
    cbs->data = data;
    cbs->len = len;
}
