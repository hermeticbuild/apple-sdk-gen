CORE_MEDIA_STAGE = $(STAGE)/CoreMedia.framework

CoreMedia: require-stage CoreVideo
	$(call stage-framework-headers,CoreMedia,CMTime CMTimeRange CMFormatDescription CMSampleBuffer CMBlockBuffer DocCExterns)
	$(call append-docc-records,CoreMedia,CMBlockBufferCustomBlockSource)
	$(call install-docc-externs,CoreMedia)
	$(call installapi,-F "$(STAGE)" \
		-install_name /System/Library/Frameworks/CoreMedia.framework/Versions/A/CoreMedia \
		-extra-public-header "$(CORE_MEDIA_STAGE)/Headers/CoreMedia.h" \
		-extra-public-header "$(CORE_MEDIA_STAGE)/Headers/DocCExterns.h",$(CORE_MEDIA_STAGE)/CoreMedia.tbd)
	mkdir -p "$(CORE_MEDIA_STAGE)/Versions/A"
	ln -s ../../CoreMedia.tbd "$(CORE_MEDIA_STAGE)/Versions/A/CoreMedia.tbd"

test-CoreMedia:
	$(call test-framework-link,CoreMedia)
	$(call test-sdk-link,CoreMedia/test.c,-framework CoreMedia,-x c++ -std=c++17)
	$(call test-sdk-link,CoreMedia/test-block-buffer.c,-framework CoreFoundation)
	$(call test-sdk-link,CoreMedia/test-block-buffer.c,-framework CoreFoundation,-x objective-c++ -std=c++17)
