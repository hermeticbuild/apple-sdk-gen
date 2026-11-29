# OpenAL-71
OPENAL_HEADERS = $(STAGE)/OpenAL.framework/Headers
OPENAL_EXPORTS = $(STAGE)/.openal-exports

OpenAL: require-stage
	$(call stage-framework-headers,OpenAL)
	@set -eu; \
		for header in al/al.h al/alc.h al/alut.h MacOSX_OALExtensions.h; do \
			git -C "$(SOURCE_ROOT)/OpenAL" show "HEAD:Source/OpenAL/$$header" > "$(OPENAL_HEADERS)/$${header##*/}"; \
		done
	git -C "$(SOURCE_ROOT)/OpenAL" show HEAD:Source/OpenAL/OpenAL.exp \
		| sed -n 's/^_\([A-Za-z_][A-Za-z0-9_]*\)$$/\1/p' > "$(OPENAL_EXPORTS)"
	$(call write-tbd,OpenAL,$(OPENAL_EXPORTS))
	rm "$(OPENAL_EXPORTS)"

test-OpenAL:
	$(call test-framework-link,OpenAL,-Wno-deprecated-declarations)
	$(call test-sdk-link,OpenAL/test.c,-framework OpenAL,-x objective-c -Wno-deprecated-declarations \
		-fmodules -fmodules-cache-path="$$work/modules")
