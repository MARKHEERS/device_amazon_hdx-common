// thor libshim: provide legacy SSL_ctrl() for old AR6004/qcom vendor blobs.
//
// A16's BoringSSL replaced OpenSSL's SSL_ctrl() dispatcher with individual
// setter/getter functions, but 2013-era thor blobs still import SSL_ctrl.
// Everything else the old blobs reference -- RSA_verify_PKCS1_PSS[_mgf1],
// EVP_{En,De}cryptFinal[_ex], ENGINE_cleanup, CONF_modules_unload,
// OBJ_cleanup -- is still exported by BoringSSL with a compatible ABI, so
// SSL_ctrl is the only symbol that needs shimming here. (The old shim also
// redefined those plus CRYPTO_malloc/realloc/free, which now only collide
// with the BoringSSL headers -- removed.)
#include <openssl/ssl.h>
#include <openssl/ssl3.h>

// Legacy OpenSSL SSL_ctrl() command numbers (from openssl/ssl.h, OpenSSL 1.0.x).
#define OPENSSL_CTRL_SET_MSG_CALLBACK_ARG   16
#define OPENSSL_CTRL_OPTIONS                32
#define OPENSSL_CTRL_MODE                   33
#define OPENSSL_CTRL_GET_READ_AHEAD         40
#define OPENSSL_CTRL_SET_READ_AHEAD         41
#define OPENSSL_CTRL_GET_MAX_CERT_LIST      50
#define OPENSSL_CTRL_SET_MAX_CERT_LIST      51
#define OPENSSL_CTRL_SET_MAX_SEND_FRAGMENT  52
#define OPENSSL_CTRL_GET_RI_SUPPORT         76
#define OPENSSL_CTRL_CLEAR_OPTIONS          77
#define OPENSSL_CTRL_CLEAR_MODE             78

extern "C" long SSL_ctrl(SSL *s, int cmd, long larg, void *parg) {
    long l;

    switch (cmd) {
        case OPENSSL_CTRL_GET_READ_AHEAD:
            return SSL_get_read_ahead(s);

        case OPENSSL_CTRL_SET_READ_AHEAD:
            l = SSL_get_read_ahead(s);
            SSL_set_read_ahead(s, (int)larg);
            return l;

        case OPENSSL_CTRL_SET_MSG_CALLBACK_ARG:
            SSL_set_msg_callback_arg(s, parg);
            return 1;

        case OPENSSL_CTRL_OPTIONS:
            return (long)SSL_set_options(s, (uint32_t)larg);

        case OPENSSL_CTRL_CLEAR_OPTIONS:
            return (long)SSL_clear_options(s, (uint32_t)larg);

        case OPENSSL_CTRL_MODE:
            return (long)SSL_set_mode(s, (uint32_t)larg);

        case OPENSSL_CTRL_CLEAR_MODE:
            return (long)SSL_clear_mode(s, (uint32_t)larg);

        case OPENSSL_CTRL_GET_MAX_CERT_LIST:
            return (long)SSL_get_max_cert_list(s);

        case OPENSSL_CTRL_SET_MAX_CERT_LIST:
            l = (long)SSL_get_max_cert_list(s);
            SSL_set_max_cert_list(s, larg);
            return l;

        case OPENSSL_CTRL_SET_MAX_SEND_FRAGMENT:
            if (larg < 512 || larg > SSL3_RT_MAX_PLAIN_LENGTH)
                return 0;
            SSL_set_max_send_fragment(s, (uint16_t)larg);
            return 1;

        case OPENSSL_CTRL_GET_RI_SUPPORT:
            return SSL_get_secure_renegotiation_support(s);

        default:
            return 0;
    }
}
