CF_STAGE = $(STAGE)/CoreFoundation.framework

define install-cf-enums
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/CoreFoundation.framework/Headers/CoreFoundation.h" \
		CoreFoundation/docc-enums.txt "$(CF_STAGE)/Headers/DocCEnums.h" --options-macro CF_OPTIONS
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_constants.py \
		"$(INPUTS)/docc" CoreFoundation "$(patsubst macosx%,%,$(SDK))" CoreFoundation/docc-constants.txt \
		"$(CF_STAGE)/Headers/DocCConstants.h" --enum-bases CoreFoundation/docc-enum-bases.txt
endef

CoreFoundation: require-stage
	@set -eu; \
		mkdir -p "$(CF_STAGE)/Headers"; \
		while IFS= read -r header; do \
			git -C "$(SOURCE_ROOT)/CF" show "HEAD:$$header" > "$(CF_STAGE)/Headers/$$header"; \
		done < CoreFoundation/headers.list
	install -m 644 "$(SOURCE_ROOT)/swift-corelibs-foundation/CoreFoundation/String.subproj/CFAttributedString.h" "$(CF_STAGE)/Headers"
	install -m 644 "$(SOURCE_ROOT)/swift-corelibs-foundation/CoreFoundation/AppServices.subproj/CFNotificationCenter.h" "$(CF_STAGE)/Headers"
	mkdir -p "$(CF_STAGE)/Resources"
	install -m 644 "$(SOURCE_ROOT)/swift-corelibs-foundation/LICENSE" "$(CF_STAGE)/Resources/swift-corelibs-foundation-LICENSE"
	patch -s -f -F 0 -V none -p1 -d "$(CF_STAGE)" < CoreFoundation/modern-c-api.patch
	patch -s -f -F 0 -V none -p1 -d "$(CF_STAGE)" < CoreFoundation/modern-framework-macros.patch
	patch -s -f -F 0 -V none -p1 -d "$(CF_STAGE)" < CoreFoundation/modern-enums.patch
	patch -s -f -F 0 -V none -p1 -d "$(CF_STAGE)" < CoreFoundation/managed-preferences.patch
	$(if $(call generated-bundle,CoreFoundation),$(call install-docc-externs,CoreFoundation))
	$(if $(call generated-bundle,CoreFoundation),$(call install-cf-enums))
	patch -s -f -F 0 -V none -p1 -d "$(CF_STAGE)" < CoreFoundation/docc-externs.patch
	$(call installapi,-F "$(STAGE)" --filetype=tbd-v5 -fapplication-extension \
		-install_name /System/Library/Frameworks/CoreFoundation.framework/Versions/A/CoreFoundation \
		-extra-public-header "$(CF_STAGE)/Headers" -extra-public-header "$(CURDIR)/CoreFoundation/installapi.h",$(CF_STAGE)/CoreFoundation.tbd)

.PHONY: CoreFoundation-versioned-tbd
CoreFoundation-versioned-tbd: CoreFoundation
	mkdir -p "$(CF_STAGE)/Versions/A"
	ln -s ../../CoreFoundation.tbd "$(CF_STAGE)/Versions/A/CoreFoundation.tbd"

test-CoreFoundation:
	$(call test-framework-link,CoreFoundation,$(application-extension-link))
