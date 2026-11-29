IOKIT_STAGE = $(STAGE)/IOKit.framework
IOKIT_XNU = $(abspath $(INPUTS)/sources/$(SDK)/xnu)
IOKIT_XNU_INSTALL = $(abspath ../components/xnu/install.mk)

define iokit-install-xnu
$(MAKE) --no-print-directory -rR -C "$$work" -f "$(IOKIT_XNU_INSTALL)" install-public \
	SRCROOT="$(IOKIT_XNU)" SOURCE="$(IOKIT_XNU)/iokit/IOKit/$(1)" \
	KIND=IF_MI INSTALL_IF_DIR="$(1)" IINCDIR=usr/include \
	SDKVERSION="$(patsubst macosx%,%,$(SDK))" DSTROOT="$$work" \
	UNIFDEF=/usr/bin/unifdef RECORDS="$$work/records"
endef

IOKit: require-stage
	@set -eu; \
	work=$$(mktemp -d "$${TMPDIR:-/tmp}/iokit-headers.XXXXXX"); \
	trap 'rm -rf -- "$$work"' EXIT; \
	$(call iokit-install-xnu,.); \
	$(call iokit-install-xnu,pwr_mgt); \
	"$(PYTHON)" IOKit/install_headers.py "$(SOURCE_ROOT)" "$$work/usr/include" "$(IOKIT_STAGE)"
	patch -s -f -F 0 -V none -p1 -d "$(IOKIT_STAGE)" < IOKit/ata-types.patch
	patch -s -f -F 0 -V none -p1 -d "$(IOKIT_STAGE)" < IOKit/usb-function-suspend.patch
	$(call write-tbd,IOKit,IOKit/exports.list)
ifneq ($(call generated-bundle,IOKit),)
	$(call merge-generated-stub,IOKit)
endif

test-IOKit:
	$(call test-framework-headers,IOKit)
	$(call test-sdk-link,IOKit/smoke.c,-framework IOKit -framework CoreFoundation,-fno-modules)
	$(call test-sdk-link,IOKit/smoke.c,-framework IOKit -framework CoreFoundation,-x objective-c -fmodules -fmodules-cache-path="$$work/modules")
