DA_STAGE = $(STAGE)/DiskArbitration.framework
DA_SOURCE = $(SOURCE_ROOT)/DiskArbitration

DiskArbitration: require-stage CoreFoundation IOKit
	mkdir -p "$(DA_STAGE)/Headers" "$(DA_STAGE)/Modules" "$(DA_STAGE)/Resources" "$(DA_STAGE)/Versions/A"
	cd "$(DA_SOURCE)" && install -m 644 $(addprefix DiskArbitration/,DiskArbitration.h DADisk.h DADissenter.h DASession.h) "$(DA_STAGE)/Headers/"
	install -m 644 "$(DA_SOURCE)/Modules/DiskArbitration.modulemap" "$(DA_STAGE)/Modules/module.modulemap"
	install -m 644 "$(DA_SOURCE)/APPLE_LICENSE" "$(DA_STAGE)/Resources/"
	$(call installapi,-iframework"$(STAGE)" -fblocks --filetype=tbd-v4 \
		-install_name /System/Library/Frameworks/DiskArbitration.framework/Versions/A/DiskArbitration \
		-current_version 1 -compatibility_version 1 \
		-extra-public-header "$(DA_STAGE)/Headers",$(DA_STAGE)/DiskArbitration.tbd)
	ln -s ../../DiskArbitration.tbd "$(DA_STAGE)/Versions/A/DiskArbitration.tbd"

test-DiskArbitration:
	$(call test-framework-link,DiskArbitration,-framework CoreFoundation)
