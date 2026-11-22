// thor_egltest: reproduce RenderEngine's AHardwareBuffer -> EGLImage -> external texture
// path outside SurfaceFlinger, and optionally poke gralloc handle fields first.
// usage: thor_egltest <format> <usage> [w h] [poke_index poke_value]...
#define EGL_EGLEXT_PROTOTYPES
#define GL_GLEXT_PROTOTYPES
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES2/gl2.h>
#include <GLES2/gl2ext.h>
#include <ui/GraphicBuffer.h>
#include <android/hardware_buffer.h>

using namespace android;

static void dumpHandle(const native_handle_t* h, const char* tag) {
    printf("%s: numFds=%d numInts=%d :", tag, h->numFds, h->numInts);
    static const char* names[] = {"fd", "fd_meta", "magic", "flags", "size", "offset",
            "bufferType", "base", "offset_meta", "gpuaddr", "format", "width", "height",
            "base_meta"};
    for (int i = 0; i < h->numFds + h->numInts; i++) {
        printf(" [%d]%s=0x%x", i, i < 14 ? names[i] : "?", h->data[i]);
    }
    printf("\n");
}

static bool tryBind(EGLDisplay dpy, GraphicBuffer* gb, GLenum target, const char* tname) {
    while (glGetError() != GL_NO_ERROR) {}
    EGLClientBuffer cb = eglGetNativeClientBufferANDROID(gb->toAHardwareBuffer());
    EGLint attrs[] = {EGL_IMAGE_PRESERVED_KHR, EGL_TRUE, EGL_NONE};
    EGLImageKHR img = eglCreateImageKHR(dpy, EGL_NO_CONTEXT, EGL_NATIVE_BUFFER_ANDROID, cb, attrs);
    printf("  [%s] eglCreateImageKHR -> %p (eglError 0x%x)\n", tname, img, eglGetError());
    if (img == EGL_NO_IMAGE_KHR) return false;
    GLuint tex = 0;
    glGenTextures(1, &tex);
    glBindTexture(target, tex);
    GLenum e1 = glGetError();
    glEGLImageTargetTexture2DOES(target, (GLeglImageOES)img);
    GLenum e2 = glGetError();
    printf("  [%s] bind err 0x%x, glEGLImageTargetTexture2DOES err 0x%x => %s\n", tname, e1, e2,
            e2 == GL_NO_ERROR ? "OK" : "FAIL");
    glDeleteTextures(1, &tex);
    eglDestroyImageKHR(dpy, img);
    return e2 == GL_NO_ERROR;
}

static void tryShader(const char* name, const char* src) {
    GLuint s = glCreateShader(GL_FRAGMENT_SHADER);
    glShaderSource(s, 1, &src, nullptr);
    glCompileShader(s);
    GLint ok = 0;
    glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    char log[512] = {0};
    glGetShaderInfoLog(s, sizeof(log) - 1, nullptr, log);
    printf("  SHADER %-34s => %s %s\n", name, ok ? "OK" : "FAIL", ok ? "" : log);
    glDeleteShader(s);
}

static void shaderTests(EGLDisplay dpy, EGLConfig cfg, int ver) {
    EGLint ctxAttrs[] = {EGL_CONTEXT_CLIENT_VERSION, ver, EGL_NONE};
    EGLContext ctx = eglCreateContext(dpy, cfg, EGL_NO_CONTEXT, ctxAttrs);
    EGLint pbAttrs[] = {EGL_WIDTH, 1, EGL_HEIGHT, 1, EGL_NONE};
    EGLSurface pb = eglCreatePbufferSurface(dpy, cfg, pbAttrs);
    if (ctx == EGL_NO_CONTEXT || !eglMakeCurrent(dpy, pb, pb, ctx)) {
        printf("ES%d context: FAILED 0x%x\n", ver, eglGetError());
        return;
    }
    printf("ES%d context: GL_VERSION='%s' GLSL='%s'\n", ver, glGetString(GL_VERSION),
            glGetString(GL_SHADING_LANGUAGE_VERSION));
    tryShader("100 + ES2 ext + texture2D",
            "#extension GL_OES_EGL_image_external : require\n"
            "precision mediump float;\nuniform samplerExternalOES s;\nvarying vec2 uv;\n"
            "void main(){ gl_FragColor = texture2D(s, uv); }\n");
    tryShader("300es + ES2 ext + texture()",
            "#version 300 es\n#extension GL_OES_EGL_image_external : require\n"
            "precision mediump float;\nuniform samplerExternalOES s;\nin vec2 uv;\n"
            "out vec4 c;\nvoid main(){ c = texture(s, uv); }\n");
    tryShader("300es + essl3 ext + texture()",
            "#version 300 es\n#extension GL_OES_EGL_image_external_essl3 : require\n"
            "precision mediump float;\nuniform samplerExternalOES s;\nin vec2 uv;\n"
            "out vec4 c;\nvoid main(){ c = texture(s, uv); }\n");
    tryShader("300es + both ext (enable) + texture()",
            "#version 300 es\n#extension GL_OES_EGL_image_external : enable\n"
            "#extension GL_OES_EGL_image_external_essl3 : enable\n"
            "precision mediump float;\nuniform samplerExternalOES s;\nin vec2 uv;\n"
            "out vec4 c;\nvoid main(){ c = texture(s, uv); }\n");
    tryShader("300es + no ext + texture()",
            "#version 300 es\n"
            "precision mediump float;\nuniform samplerExternalOES s;\nin vec2 uv;\n"
            "out vec4 c;\nvoid main(){ c = texture(s, uv); }\n");
    tryShader("300es + ES2 ext + texture2D",
            "#version 300 es\n#extension GL_OES_EGL_image_external : require\n"
            "precision mediump float;\nuniform samplerExternalOES s;\nin vec2 uv;\n"
            "out vec4 c;\nvoid main(){ c = texture2D(s, uv); }\n");
    eglMakeCurrent(dpy, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
    eglDestroySurface(dpy, pb);
    eglDestroyContext(dpy, ctx);
}

int main(int argc, char** argv) {
    if (argc == 2 && !strcmp(argv[1], "shaders")) {
        EGLDisplay d = eglGetDisplay(EGL_DEFAULT_DISPLAY);
        eglInitialize(d, nullptr, nullptr);
        EGLint a3[] = {EGL_RENDERABLE_TYPE, 0x40 /*ES3*/, EGL_SURFACE_TYPE, EGL_PBUFFER_BIT,
                EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_NONE};
        EGLConfig c; EGLint cn = 0;
        eglChooseConfig(d, a3, &c, 1, &cn);
        printf("ES3 configs: %d\n", cn);
        shaderTests(d, c, 3);
        shaderTests(d, c, 2);
        return 0;
    }
    if (argc < 3) {
        printf("usage: %s <format> <usage> [w h] [poke_idx poke_val]...\n", argv[0]);
        return 1;
    }
    uint32_t fmt = strtoul(argv[1], nullptr, 0);
    uint64_t usage = strtoull(argv[2], nullptr, 0);
    int w = argc > 4 ? atoi(argv[3]) : 720, h = argc > 4 ? atoi(argv[4]) : 480;

    EGLDisplay dpy = eglGetDisplay(EGL_DEFAULT_DISPLAY);
    eglInitialize(dpy, nullptr, nullptr);
    EGLint cfgAttrs[] = {EGL_RENDERABLE_TYPE, EGL_OPENGL_ES2_BIT, EGL_SURFACE_TYPE, EGL_PBUFFER_BIT,
            EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_NONE};
    EGLConfig cfg; EGLint n = 0;
    eglChooseConfig(dpy, cfgAttrs, &cfg, 1, &n);
    EGLint ctxAttrs[] = {EGL_CONTEXT_CLIENT_VERSION, 2, EGL_NONE};
    EGLContext ctx = eglCreateContext(dpy, cfg, EGL_NO_CONTEXT, ctxAttrs);
    EGLint pbAttrs[] = {EGL_WIDTH, 1, EGL_HEIGHT, 1, EGL_NONE};
    EGLSurface pb = eglCreatePbufferSurface(dpy, cfg, pbAttrs);
    if (!eglMakeCurrent(dpy, pb, pb, ctx)) {
        printf("eglMakeCurrent failed 0x%x\n", eglGetError());
        return 2;
    }
    printf("GL_RENDERER=%s\n", glGetString(GL_RENDERER));

    sp<GraphicBuffer> gb = new GraphicBuffer(w, h, fmt, 1, usage, "thor_egltest");
    if (gb->initCheck() != OK) {
        printf("GraphicBuffer alloc failed %d (fmt 0x%x usage 0x%llx)\n", gb->initCheck(), fmt,
                (unsigned long long)usage);
        return 3;
    }
    printf("alloc %dx%d fmt=0x%x usage=0x%llx stride=%d\n", w, h, fmt, (unsigned long long)usage,
            gb->getStride());
    native_handle_t* nh = const_cast<native_handle_t*>(gb->handle);
    dumpHandle(nh, "handle");
    for (int i = 5; i + 1 < argc; i += 2) {
        int idx = atoi(argv[i]);
        uint32_t val = strtoul(argv[i + 1], nullptr, 0);
        printf("poke data[%d] 0x%x -> 0x%x\n", idx, nh->data[idx], val);
        nh->data[idx] = (int)val;
    }
    if (argc > 5) dumpHandle(nh, "poked ");
    bool ext = tryBind(dpy, gb.get(), GL_TEXTURE_EXTERNAL_OES, "EXTERNAL");
    bool t2d = tryBind(dpy, gb.get(), GL_TEXTURE_2D, "TEX_2D");
    printf("RESULT fmt=0x%x usage=0x%llx external=%s tex2d=%s\n", fmt, (unsigned long long)usage,
            ext ? "OK" : "FAIL", t2d ? "OK" : "FAIL");
    return 0;
}
