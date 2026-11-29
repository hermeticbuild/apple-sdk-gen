CORE_SERVICES_STAGE = $(STAGE)/CoreServices.framework
CORE_SERVICES_CHILDREN = $(CORE_SERVICES_STAGE)/Versions/A/Frameworks
LAUNCH_SERVICES_STAGE = $(CORE_SERVICES_CHILDREN)/LaunchServices.framework
LAUNCH_SERVICES_INSTALL_NAME := /System/Library/Frameworks/CoreServices.framework/Versions/A/Frameworks/LaunchServices.framework/Versions/A/LaunchServices
CARBON_CORE_STAGE = $(CORE_SERVICES_CHILDREN)/CarbonCore.framework
CARBON_CORE_INSTALL_NAME := /System/Library/Frameworks/CoreServices.framework/Versions/A/Frameworks/CarbonCore.framework/Versions/A/CarbonCore
CARBON_HEADER_SOURCE = $(INPUTS)/sources/$(SDK)/CarbonHeaders
FSEVENTS_STAGE = $(CORE_SERVICES_CHILDREN)/FSEvents.framework
FSEVENTS_INSTALL_NAME := /System/Library/Frameworks/CoreServices.framework/Versions/A/Frameworks/FSEvents.framework/Versions/A/FSEvents
LLVM_READTAPI ?= $(dir $(CLANG))llvm-readtapi

CoreServices: require-stage CoreFoundation-versioned-tbd
	$(call stage-framework-headers,CoreServices)
	install -m 644 CoreServices/module.modulemap "$(CORE_SERVICES_STAGE)/Modules/module.modulemap"
	mkdir -p "$(CARBON_CORE_STAGE)/Headers" "$(CARBON_CORE_STAGE)/Versions/A"
	install -m 644 CoreServices/CarbonCore/CarbonCore.h "$(CARBON_HEADER_SOURCE)/MacErrors.h" \
		"$(CARBON_HEADER_SOURCE)/Endian.h" "$(CARBON_CORE_STAGE)/Headers/"
	ln -s Versions/A/Frameworks "$(CORE_SERVICES_STAGE)/Frameworks"
	$(call installapi,-iframework"$(STAGE)" -iframework"$(CORE_SERVICES_CHILDREN)" --filetype=tbd-v4 -fapplication-extension \
		-install_name "$(CARBON_CORE_INSTALL_NAME)" \
		-extra-public-header "$(CARBON_CORE_STAGE)/Headers/Endian.h",$(CARBON_CORE_STAGE)/Versions/A/CarbonCore.tbd)
	test -s "$(CARBON_CORE_STAGE)/Versions/A/CarbonCore.tbd"
	ln -s Versions/A/CarbonCore.tbd "$(CARBON_CORE_STAGE)/CarbonCore.tbd"
	mkdir -p "$(FSEVENTS_STAGE)/Headers" "$(FSEVENTS_STAGE)/Versions/A"
	install -m 644 CoreServices/Headers/FSEvents.h "$(FSEVENTS_STAGE)/Headers/"
	ln -sf ../Versions/A/Frameworks/FSEvents.framework/Headers/FSEvents.h "$(CORE_SERVICES_STAGE)/Headers/FSEvents.h"
	$(call installapi,-iframework"$(STAGE)" -iframework"$(CORE_SERVICES_CHILDREN)" --filetype=tbd-v4 -fapplication-extension \
		-install_name "$(FSEVENTS_INSTALL_NAME)" \
		-extra-public-header "$(FSEVENTS_STAGE)/Headers/FSEvents.h",$(FSEVENTS_STAGE)/Versions/A/FSEvents.tbd)
	test -s "$(FSEVENTS_STAGE)/Versions/A/FSEvents.tbd"
	ln -s Versions/A/FSEvents.tbd "$(FSEVENTS_STAGE)/FSEvents.tbd"
	mkdir -p "$(LAUNCH_SERVICES_STAGE)/Headers" "$(LAUNCH_SERVICES_STAGE)/Versions/A"
	install -m 644 CoreServices/LaunchServices/*.h "$(LAUNCH_SERVICES_STAGE)/Headers/"
	ln -s ../Versions/A/Frameworks/LaunchServices.framework/Headers/LaunchServices.h "$(CORE_SERVICES_STAGE)/Headers/LaunchServices.h"
	ln -s ../Versions/A/Frameworks/LaunchServices.framework/Headers/UTType.h "$(CORE_SERVICES_STAGE)/Headers/UTType.h"
	$(call installapi,-iframework"$(STAGE)" -iframework"$(CORE_SERVICES_CHILDREN)" --filetype=tbd-v4 \
		-install_name "$(LAUNCH_SERVICES_INSTALL_NAME)" \
		-extra-public-header "$(LAUNCH_SERVICES_STAGE)/Headers",$(LAUNCH_SERVICES_STAGE)/Versions/A/LaunchServices.tbd)
	test -s "$(LAUNCH_SERVICES_STAGE)/Versions/A/LaunchServices.tbd"
	ln -s Versions/A/LaunchServices.tbd "$(LAUNCH_SERVICES_STAGE)/LaunchServices.tbd"
	install -m 644 CoreServices/CoreServices.tbd "$(CORE_SERVICES_STAGE)/Versions/A/CoreServices.tbd"
	$(if $(CORE_SERVICES_TBD),$(merge-core-services-tbd))
	ln -s Versions/A/CoreServices.tbd "$(CORE_SERVICES_STAGE)/CoreServices.tbd"

define merge-core-services-tbd
@set -eu; \
	work=$$(mktemp -d "$${TMPDIR:-/tmp}/core-services-tbd.XXXXXX"); \
	trap 'rm -rf -- "$$work"' EXIT; \
	sed "/^install-name:/s|/CoreServices.framework/CoreServices'|/CoreServices.framework/Versions/A/CoreServices'|" \
		"$(CORE_SERVICES_TBD)" > "$$work/generated.tbd"; \
	"$(LLVM_READTAPI)" -merge --filetype=tbd-v4 "$$work/generated.tbd" \
		"$(CORE_SERVICES_STAGE)/Versions/A/CoreServices.tbd" -o "$$work/merged.tbd"; \
	install -m 644 "$$work/merged.tbd" "$(CORE_SERVICES_STAGE)/Versions/A/CoreServices.tbd"
endef

test-CoreServices:
	$(call test-sdk-link,CoreServices/test.c,-framework CoreServices -framework CoreFoundation,-Wno-deprecated-declarations)

.PHONY: test-fsevents
test-fsevents:
	$(call test-sdk-link,CoreServices/test-fsevents.c,-framework CoreServices -framework CoreFoundation)
	$(call test-sdk-link,CoreServices/test-fsevents.c,-framework CoreServices -framework CoreFoundation,-x objective-c -fmodules -fmodules-cache-path="$$work/modules")
