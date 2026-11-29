#include <OpenGL/OpenGL.h>

_Static_assert(kCGLPFAColorSize == 8 && kCGLCPSwapInterval == 222, "CGL attributes");
_Static_assert(kCGLRPAccelerated == 73, "CGL renderer query");

int main(void) {
    GLint major = 0, minor = 0;
    CGLGetVersion(&major, &minor);
    return major < 1 || !CGLErrorString(kCGLNoError);
}
