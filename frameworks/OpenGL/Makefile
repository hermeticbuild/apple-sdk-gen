OPENGL_STAGE := $(STAGE)/OpenGL.framework

OpenGL: require-stage
	mkdir -p "$(OPENGL_STAGE)/Headers" "$(OPENGL_STAGE)/Modules" "$(OPENGL_STAGE)/Resources" "$(OPENGL_STAGE)/Versions/A"
	"$(PYTHON)" -B OpenGL/generate_cgl.py "$(SOURCE_ROOT)" "$(OPENGL_STAGE)/Headers"
	install -m 644 OpenGL/module.modulemap "$(OPENGL_STAGE)/Modules/"
	install -m 644 "$(SOURCE_ROOT)/apitrace/LICENSE" "$(OPENGL_STAGE)/Resources/apitrace-LICENSE"
	sed -n '3,22{s/^# *//;p;}' "$(SOURCE_ROOT)/apitrace/specs/cglapi.py" > "$(OPENGL_STAGE)/Resources/cglapi-LICENSE"
	install -m 644 "$(SOURCE_ROOT)/cgl-rs/LICENSE-MIT" "$(OPENGL_STAGE)/Resources/cgl-rs-LICENSE"
	$(call installapi,-iframework"$(STAGE)" --filetype=tbd-v4 -fapplication-extension \
		-install_name /System/Library/Frameworks/OpenGL.framework/Versions/A/OpenGL \
		-current_version 1 -compatibility_version 1 \
		-extra-public-header "$(OPENGL_STAGE)/Headers",$(OPENGL_STAGE)/OpenGL.tbd)
	ln -s ../../OpenGL.tbd "$(OPENGL_STAGE)/Versions/A/OpenGL.tbd"

test-OpenGL:
	$(call test-framework-link,OpenGL,-Wno-deprecated-declarations $(application-extension-link))
