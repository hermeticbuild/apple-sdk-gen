#include <OpenGL/OpenGL.h>

#ifdef OPENGL_TEST_CORE
#include <OpenGL/gl3.h>
#if !defined(GL_VERSION_4_1) || defined(GL_VERSION_4_2) || defined(GL_MATRIX_MODE)
#error Unexpected core profile
#endif
static PFNGLTEXIMAGE2DMULTISAMPLEPROC const profile_symbol __attribute__((used)) = glTexImage2DMultisample;
#else
#include <OpenGL/gl.h>
#if !defined(GL_VERSION_2_1) || defined(GL_VERSION_3_0)
#error Unexpected legacy profile
#endif
_Static_assert(GL_ALL_ATTRIB_BITS == 0x000fffff, "legacy attribute mask");
static void (*const profile_symbol)(GLenum) __attribute__((used)) = glBegin;
#endif

int main(void) {
    return CGLGetCurrentContext() != 0;
}
