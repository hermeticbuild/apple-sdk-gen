OPENGL_STAGE := $(STAGE)/OpenGL.framework
OPENGL_LIB_DIR = $(OPENGL_STAGE)/Versions/A/Libraries
OPENGL_INSTALL_NAME = /System/Library/Frameworks/OpenGL.framework/Versions/A
OPENGL_INSTALLAPI = -iframework"$(STAGE)" --filetype=tbd-v4 -fapplication-extension \
	-current_version 1 -compatibility_version 1
LIBGL_INSTALLAPI = $(OPENGL_INSTALLAPI) -install_name $(OPENGL_INSTALL_NAME)/Libraries/libGL.dylib

OpenGL: require-stage
	mkdir -p "$(OPENGL_STAGE)/Headers" "$(OPENGL_STAGE)/Modules" "$(OPENGL_STAGE)/Resources" "$(OPENGL_LIB_DIR)"
	"$(PYTHON)" -B OpenGL/generate_cgl.py "$(SOURCE_ROOT)" "$(OPENGL_STAGE)/Headers"
	"$(PYTHON)" -B OpenGL/generate_gl.py "$(SOURCE_ROOT)/OpenGL-Registry/xml/gl.xml" "$(OPENGL_STAGE)/Headers"
	install -m 644 OpenGL/module.modulemap "$(OPENGL_STAGE)/Modules/"
	install -m 644 "$(SOURCE_ROOT)/apitrace/LICENSE" "$(OPENGL_STAGE)/Resources/apitrace-LICENSE"
	sed -n '3,22{s/^# *//;p;}' "$(SOURCE_ROOT)/apitrace/specs/cglapi.py" > "$(OPENGL_STAGE)/Resources/cglapi-LICENSE"
	install -m 644 "$(SOURCE_ROOT)/cgl-rs/LICENSE-MIT" "$(OPENGL_STAGE)/Resources/cgl-rs-LICENSE"
	install -m 644 OpenGL/Apache-2.0.txt "$(OPENGL_STAGE)/Resources/Khronos-OpenGL-Registry-LICENSE"
	$(call installapi,$(LIBGL_INSTALLAPI) \
		-extra-public-header "$(OPENGL_STAGE)/Headers/gl.h" \
		-extra-public-header "$(OPENGL_STAGE)/Headers/CGLCurrent.h",$(STAGE)/OpenGL-legacy.tbd)
	$(call installapi,$(LIBGL_INSTALLAPI) \
		-extra-public-header "$(OPENGL_STAGE)/Headers/gl3.h",$(STAGE)/OpenGL-core.tbd)
	"$(dir $(CLANG))llvm-readtapi" -merge --filetype=tbd-v4 "$(STAGE)/OpenGL-legacy.tbd" \
		"$(STAGE)/OpenGL-core.tbd" -o "$(OPENGL_LIB_DIR)/libGL.tbd"
	rm "$(STAGE)/OpenGL-legacy.tbd" "$(STAGE)/OpenGL-core.tbd"
	$(call installapi,$(OPENGL_INSTALLAPI) -install_name $(OPENGL_INSTALL_NAME)/OpenGL \
		-reexport_library "$(OPENGL_LIB_DIR)/libGL.tbd" \
		-extra-public-header "$(OPENGL_STAGE)/Headers/OpenGL.h" \
		-extra-public-header "$(OPENGL_STAGE)/Headers/CGLIOSurface.h",$(OPENGL_STAGE)/OpenGL.tbd)
	ln -s ../../OpenGL.tbd "$(OPENGL_STAGE)/Versions/A/OpenGL.tbd"

test-OpenGL:
	$(call test-framework-link,OpenGL,-Wno-deprecated-declarations $(application-extension-link))
	$(call test-sdk-link,OpenGL/test-gl.c,-framework OpenGL $(application-extension-link),-DGL_SILENCE_DEPRECATION)
	$(call test-sdk-link,OpenGL/test-gl.c,-framework OpenGL $(application-extension-link),-DGL_SILENCE_DEPRECATION -DOPENGL_TEST_CORE)
