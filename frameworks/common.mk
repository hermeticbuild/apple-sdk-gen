# Emit only the format shared by the small C framework stubs.
define write-tbd
@set -eu; \
	targets='[ arm64-macos ]'; \
	{ \
		printf '%s\n' '--- !tapi-tbd' 'tbd-version: 4' "targets: $$targets" \
			"install-name: '/System/Library/Frameworks/$(1).framework/$(1)'"; \
		if test -n "$(2)"; then \
			symbols=$$(LC_ALL=C sort -u "$(2)"); \
			test -n "$$symbols"; \
			printf 'exports:\n  - targets: %s\n    symbols: [' "$$targets"; \
			separator=' '; \
			for symbol in $$symbols; do \
				printf "%s'_%s'" "$$separator" "$$symbol"; \
				separator=', '; \
			done; \
			printf ' ]\n'; \
		fi; \
		printf '%s\n' '...'; \
	} > "$(STAGE)/$(1).framework/$(1).tbd"
endef

define stage-framework-headers
	mkdir -p "$(STAGE)/$(1).framework/Headers" "$(STAGE)/$(1).framework/Modules"
	install -m 644 $(1)/Headers/*.h "$(STAGE)/$(1).framework/Headers/"
	@set -eu; { \
		printf 'framework module %s [system] {\n  umbrella header "%s.h"\n' '$(1)' '$(1)'; \
		for name in $(2); do \
			header="$(STAGE)/$(1).framework/Headers/$$name.h"; \
			if test ! -f "$$header"; then printf '#import <%s/%s.h>\n' '$(1)' '$(1)' > "$$header"; fi; \
			printf '  textual header "%s.h"\n' "$$name"; \
		done; \
		printf '  export *\n  module * { export * }\n}\n'; \
	} > "$(STAGE)/$(1).framework/Modules/module.modulemap"
endef

define stage-local-framework
	$(call stage-framework-headers,$(1))
	$(call write-tbd,$(1),$(2))
endef

define append-docc-records
	bash ../tools/fetch_docc_snapshot.sh "$(SOURCE_LOCK)" "$(INPUTS)/docc" "$(INPUTS)/downloads" --verify
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_records.py "$(INPUTS)/docc" $(1) $(2) \
		>> "$(STAGE)/$(1).framework/Headers/$(1).h"
endef

# A selected DocC generation may omit frameworks staged as dependencies.
generated-bundle = $(and $(GENERATED_FRAMEWORKS),$(wildcard $(GENERATED_FRAMEWORKS)/$(1).framework))

define install-docc-externs
	"$(PYTHON)" generate_docc_externs.py \
		"$(GENERATED_FRAMEWORKS)/$(1).framework/Headers/$(1).h" \
		"$(1)/docc-externs.txt" "$(STAGE)/$(1).framework/Headers/DocCExterns.h" $(2)
endef

define install-docc-classes
	"$(PYTHON)" generate_docc_interfaces.py \
		"$(GENERATED_FRAMEWORKS)/$(1).framework/Headers/$(1).h" \
		"$(1)/docc-interfaces.txt" "$(STAGE)/$(1).framework/Headers/$(2).h"
endef

define install-docc-protocols
	"$(PYTHON)" generate_docc_interfaces.py \
		"$(GENERATED_FRAMEWORKS)/$(1).framework/Headers/$(1).h" \
		"$(1)/docc-protocols.txt" "$(STAGE)/$(1).framework/Headers/DocCProtocols.h" --protocols $(2)
endef

define install-docc-members
	"$(PYTHON)" generate_docc_interfaces.py \
		"$(GENERATED_FRAMEWORKS)/$(1).framework/Headers/$(1).h" \
		"$(1)/docc-members.txt" "$(STAGE)/$(1).framework/Headers/DocCMembers.h" --members
endef

define install-audio-docc-enums
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/$(1).framework/Headers/$(1).h" \
		"$(1)/docc-enums.txt" "$(STAGE)/$(1).framework/Headers/DocCEnums.h" \
		--options-macro CF_OPTIONS --anonymous "$(1)/docc-anonymous-enums.txt" $(2)
endef

define install-audio-docc-objc-enums
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/$(1).framework/Headers/$(1).h" \
		"$(1)/docc-objc-enums.txt" "$(STAGE)/$(1).framework/Headers/DocCObjCEnums.h" --options-macro CF_OPTIONS
endef

# Keep the generated audio exports alongside the C header profile's exports.
define merge-generated-stub
@set -eu; \
	stub="$(STAGE)/$(1).framework/$(1).tbd"; \
	"$(dir $(CLANG))llvm-readtapi" -merge --filetype=tbd-v4 \
		"$(GENERATED_FRAMEWORKS)/$(1).framework/$(1).tbd" "$$stub" -o "$$stub.merged"; \
	mv "$$stub.merged" "$$stub"
endef

# Protect the source and the final output from direct staging invocations.
.PHONY: require-stage
require-stage:
	@test -n "$(STAGE)" && test -d "$(STAGE)" || { echo "Run make install to stage frameworks." >&2; exit 1; }

CLANG_INSTALLAPI ?= $(dir $(CLANG))clang-installapi
INSTALLAPI_MIN ?= 11.0
objc-installapi = -iframework"$(STAGE)" -isystem "$(OBJC4_INSTALL)/usr/include" --filetype=tbd-v4 -fobjc-arc

# InstallAPI can report a header error even when it returns success.
define installapi
@set -eu; \
	test -x "$(CLANG)" && test -x "$(CLANG_INSTALLAPI)" && test -n "$(C_INSTALL)" && test -d "$(C_INSTALL)/usr/include" \
		|| { echo "Set CLANG to the pinned LLVM projection and C_INSTALL to the generated C tree." >&2; exit 1; }; \
	resource=$$("$(CLANG)" --no-default-config -print-resource-dir); \
	diagnostics=$$(mktemp "$${TMPDIR:-/tmp}/installapi.XXXXXX"); \
	trap 'rm -f -- "$$diagnostics"' EXIT; \
	if ! "$(CLANG_INSTALLAPI)" -x "$(or $(3),c)" -nostdinc -isysroot "$(C_INSTALL)" \
		-isystem "$$resource/include" -isystem "$(C_INSTALL)/usr/include" \
		-dynamiclib -target "arm64-apple-macos$(INSTALLAPI_MIN)" \
		$(1) -o "$(2)" 2>"$$diagnostics" || test -s "$$diagnostics"; then \
		cat "$$diagnostics" >&2; exit 1; \
	fi
endef

test-clang = "$(CLANG)" --no-default-config -target "$$cpu-apple-macos14.0" -isysroot "$(SDK)" \
	-nostdinc -isystem "$$resource/include" -isystem "$(SDK)/usr/include" \
	$(if $(wildcard $(SDK)/System/Library/Frameworks),-iframework "$(SDK)/System/Library/Frameworks") -std=c11 -Werror

SDK_TEST_ARCHS := arm64

define test-sdk-link
@set -eu; \
	work=$$(mktemp -d "$${TMPDIR:-/tmp}/framework-tests.XXXXXX"); \
	trap 'rm -rf -- "$$work"' EXIT; \
	resource=$$("$(CLANG)" --no-default-config -print-resource-dir); \
	for cpu in $(SDK_TEST_ARCHS); do \
		$(test-clang) $(3) -fuse-ld=lld -nostdlib "$(1)" $(2) -lSystem -o "$$work/test-$$cpu"; \
		if test "$(RUN)" = 1; then "$$work/test-$$cpu"; fi; \
		echo "$$cpu $(@:test-%=%) link probe passed"; \
	done
endef

test-framework-link = $(call test-sdk-link,$(1)/test.c,-framework "$(1)" $(2))
test-objc-modules = $(call test-sdk-link,$(1)/test.m,-fobjc-arc -framework "$(1)" -lobjc -lc++ -lc++abi,\
	-x objective-c++ -std=$(or $(2),c++17) -fmodules -fcxx-modules -fmodules-cache-path="$$work/modules")

define test-objc-protocols
@set -eu; \
	resource=$$("$(CLANG)" --no-default-config -print-resource-dir); \
	for cpu in $(SDK_TEST_ARCHS); do \
		$(test-clang) -fsyntax-only -fobjc-arc -Werror=objc-method-access -Werror=protocol \
			-Werror=nullable-to-nonnull-conversion -x objective-c "$(1)"; \
		$(test-clang) -fsyntax-only -fobjc-arc -Werror=objc-method-access -Werror=protocol \
			-Werror=nullable-to-nonnull-conversion -x objective-c++ -std=c++17 "$(1)"; \
		echo "$$cpu $(@:test-%=%) Objective-C and Objective-C++ probes passed"; \
	done
endef

# Treat an unsafe-dylib diagnostic as a failed link probe.
application-extension-link = -fapplication-extension -Wl,-fatal_warnings

define test-framework-headers
@set -eu; \
	resource=$$("$(CLANG)" --no-default-config -print-resource-dir); \
	for cpu in $(SDK_TEST_ARCHS); do \
		$(test-clang) -fsyntax-only "$(1)/$(or $(2),test.c)"; \
		echo "$$cpu $(1) header probe passed"; \
	done
endef
