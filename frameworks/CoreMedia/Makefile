CORE_MEDIA_STAGE = $(STAGE)/CoreMedia.framework
CORE_MEDIA_DOCC_RECORDS = CMBlockBufferCustomBlockSource CMBufferCallbacks CMSampleTimingInfo CMTimeMapping
CORE_MEDIA_DOCC_C_TYPES = \
	CMAttachmentBearerRef CMAttachmentMode CMAudioFormatDescriptionRef CMAudioFormatDescriptionMask \
	CMBlockBufferRef CMBlockBufferFlags CMBufferRef CMBufferQueueRef CMBufferQueueTriggerToken \
	CMBufferQueueTriggerCondition CMClockRef CMClockOrTimebaseRef CMClosedCaptionDescriptionFlavor \
	CMClosedCaptionFormatDescriptionRef CMImageDescriptionFlavor CMItemCount CMItemIndex \
	CMMediaType CMMemoryPoolRef CMMetadataDescriptionFlavor CMMetadataFormatDescriptionRef \
	CMMetadataFormatType CMMuxedFormatDescriptionRef CMMuxedStreamType CMSimpleQueueRef \
	CMSoundDescriptionFlavor CMTaggedBufferGroupFormatDescriptionRef CMTaggedBufferGroupRef \
	CMTextDescriptionFlavor CMTextDisplayFlags CMTextFormatDescriptionRef CMTextJustificationValue \
	CMTimebaseRef CMTimeCodeDescriptionFlavor CMTimeCodeFormatDescriptionRef CMTimeCodeFormatType \
	CMVideoCodecType
CORE_MEDIA_DOCC_CALLBACKS = \
	CMBufferQueueTriggerCallback CMBufferQueueTriggerHandler CMBufferValidationCallback CMBufferValidationHandler \
	CMSampleBufferInvalidateCallback CMSampleBufferInvalidateHandler \
	CMSampleBufferMakeDataReadyCallback CMSampleBufferMakeDataReadyHandler
CORE_MEDIA_DOCC_NO_ARGS = \
	CMBlockBufferGetTypeID CMBufferQueueGetCallbacksForSampleBuffersSortedByOutputPTS \
	CMBufferQueueGetCallbacksForUnsortedSampleBuffers CMBufferQueueGetTypeID CMClockGetHostTimeClock CMClockGetTypeID \
	CMFormatDescriptionGetTypeID CMMemoryPoolGetTypeID CMMetadataDataTypeRegistryGetBaseDataTypes \
	CMSampleBufferGetTypeID CMSimpleQueueGetTypeID CMTaggedBufferGroupGetTypeID CMTimebaseGetTypeID \
	CMVideoFormatDescriptionGetExtensionKeysCommonWithImageBuffers

CoreMedia: require-stage CoreAudio CoreAudioTypes CoreVideo
	$(call stage-framework-headers,CoreMedia,CMTime CMTimeRange CMFormatDescription CMSampleBuffer CMBlockBuffer CMBase CMBufferQueue CMSync CMTag CMTagCollection DocCEnums DocCConstants DocCExterns)
	$(call append-docc-records,CoreMedia,$(CORE_MEDIA_DOCC_RECORDS))
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/CoreMedia.framework/Headers/CoreMedia.h" CoreMedia/docc-enums.txt \
		"$(CORE_MEDIA_STAGE)/Headers/DocCEnums.h" --options-macro CF_OPTIONS
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_constants.py \
		"$(INPUTS)/docc" CoreMedia "$(patsubst macosx%,%,$(SDK))" CoreMedia/docc-constants.txt \
		"$(CORE_MEDIA_STAGE)/Headers/DocCConstants.h" --enum-bases CoreMedia/docc-enum-bases.txt
	printf '\n#include <CoreMedia/DocCExterns.h>\n#include <CoreMedia/CMSampleBuffer.h>\n#include <CoreMedia/CMTagCollection.h>\n' \
		>> "$(CORE_MEDIA_STAGE)/Headers/CoreMedia.h"
	$(call install-docc-externs,CoreMedia,--c-typedefs $(CORE_MEDIA_DOCC_C_TYPES) \
		--callback-typedefs $(CORE_MEDIA_DOCC_CALLBACKS) --void-prototypes $(CORE_MEDIA_DOCC_NO_ARGS))
	patch -f -s -F 0 -V none "$(CORE_MEDIA_STAGE)/Headers/DocCExterns.h" CoreMedia/docc-externs.patch
	patch -f -s -F 0 -V none "$(CORE_MEDIA_STAGE)/Headers/DocCExterns.h" CoreMedia/docc-externs-nullability.patch
	$(call installapi,-F "$(STAGE)" -fblocks \
		-install_name /System/Library/Frameworks/CoreMedia.framework/Versions/A/CoreMedia \
		-extra-public-header "$(CORE_MEDIA_STAGE)/Headers/CoreMedia.h" \
		-extra-public-header "$(CORE_MEDIA_STAGE)/Headers/CMSampleBuffer.h" \
		-extra-public-header "$(CORE_MEDIA_STAGE)/Headers/CMTagCollection.h" \
		-extra-public-header "$(CORE_MEDIA_STAGE)/Headers/DocCExterns.h",$(CORE_MEDIA_STAGE)/CoreMedia.tbd)
	mkdir -p "$(CORE_MEDIA_STAGE)/Versions/A"
	ln -s ../../CoreMedia.tbd "$(CORE_MEDIA_STAGE)/Versions/A/CoreMedia.tbd"

.PHONY: test-CoreMedia-nullability
test-CoreMedia: test-CoreMedia-nullability
	$(call test-framework-link,CoreMedia)
	$(call test-sdk-link,CoreMedia/test.c,-framework CoreMedia,-x c++ -std=c++17)
	$(call test-sdk-link,CoreMedia/test-block-buffer.c,-framework CoreFoundation)
	$(call test-sdk-link,CoreMedia/test-block-buffer.c,-framework CoreFoundation,-x objective-c++ -std=c++17)
	$(call test-sdk-link,CoreMedia/test-externs.c,-framework CoreMedia -framework CoreFoundation,-fblocks)
	$(call test-sdk-link,CoreMedia/test-externs.c,-framework CoreMedia -framework CoreFoundation,-x c++ -std=c++17 -fblocks)

test-CoreMedia-nullability: check-test-tools
	@set -eu; \
		resource=$$("$(CLANG)" --no-default-config -print-resource-dir); \
		for cpu in $(SDK_TEST_ARCHS); do \
			flags="-fsyntax-only -fblocks -Werror=nonnull -Xclang -verify -Xclang -verify-ignore-unexpected=note"; \
			$(test-clang) $$flags -x c CoreMedia/test-nullability.c; \
			$(test-clang) $$flags -x c++ -std=c++17 CoreMedia/test-nullability.c; \
			echo "$$cpu CoreMedia nullability probes passed in C and C++"; \
		done
