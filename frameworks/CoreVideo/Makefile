CORE_VIDEO_STAGE = $(STAGE)/CoreVideo.framework
CORE_VIDEO_DOCC_RECORDS = CVTime CVSMPTETime CVTimeStamp CVPlanarComponentInfo \
	CVPlanarPixelBufferInfo CVPlanarPixelBufferInfo_YCbCrBiPlanar CVPlanarPixelBufferInfo_YCbCrPlanar
CORE_VIDEO_DOCC_C_TYPES = \
	CVDisplayLinkRef CVMetalBufferRef CVMetalBufferCacheRef CVOpenGLBufferRef CVOpenGLBufferPoolRef \
	CVOpenGLTextureRef CVOpenGLTextureCacheRef CVPixelBufferPoolRef
CORE_VIDEO_DOCC_NO_ARGS = \
	CVDisplayLinkGetTypeID CVGetCurrentHostTime CVGetHostClockFrequency \
	CVGetHostClockMinimumTimeDelta CVMetalBufferCacheGetTypeID CVMetalBufferGetTypeID \
	CVOpenGLBufferGetTypeID CVOpenGLBufferPoolGetTypeID CVOpenGLTextureCacheGetTypeID \
	CVOpenGLTextureGetTypeID CVPixelBufferGetTypeID CVPixelBufferPoolGetTypeID

define install-core-video-docc-constants
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_constants.py "$(INPUTS)/docc" \
		CoreVideo "$(patsubst macosx%,%,$(SDK))" "CoreVideo/$(1)" "$(CORE_VIDEO_STAGE)/Headers/$(2).h"
endef

define install-core-video-docc-enums
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/CoreVideo.framework/Headers/CoreVideo.h" \
		CoreVideo/docc-enums.txt "$(CORE_VIDEO_STAGE)/Headers/DocCEnums.h"
endef

define install-core-video-docc-timing-and-buffers
	bash ../tools/fetch_docc_snapshot.sh "$(SOURCE_LOCK)" "$(INPUTS)/docc" "$(INPUTS)/downloads" --verify
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_records.py "$(INPUTS)/docc" \
		CoreVideo $(CORE_VIDEO_DOCC_RECORDS) > "$(CORE_VIDEO_STAGE)/Headers/DocCRecords.h"
	"$(PYTHON)" generate_docc_externs.py "$(GENERATED_FRAMEWORKS)/CoreVideo.framework/Headers/CoreVideo.h" \
		CoreVideo/docc-extra-externs.txt "$(CORE_VIDEO_STAGE)/Headers/DocCBufferExtras.h" \
		--callback-typedefs CVDisplayLinkOutputCallback CVDisplayLinkOutputHandler CVFillExtendedPixelsCallBack CVPixelBufferReleasePlanarBytesCallback
	"$(PYTHON)" generate_docc_externs.py "$(GENERATED_FRAMEWORKS)/CoreVideo.framework/Headers/CoreVideo.h" \
		CoreVideo/docc-metal-externs.txt "$(CORE_VIDEO_STAGE)/Headers/DocCMetalExtras.h" \
		--c-typedefs CVMetalTextureCacheRef CVMetalTextureRef \
		--void-prototypes CVMetalTextureCacheGetTypeID CVMetalTextureGetTypeID
endef

CoreVideo: require-stage CoreFoundation-versioned-tbd
	$(call stage-framework-headers,CoreVideo,CVBase CVBuffer CVImageBuffer CVPixelBuffer CVPixelBufferPool CVReturn \
		$(if $(call generated-bundle,CoreVideo),CVDisplayLink CVMetalTexture CVMetalTextureCache CVPixelFormatDescription \
			DocCBayerPatterns DocCBufferExtras DocCEnums DocCExterns DocCMetalExtras DocCPixelFormats DocCRecords DocCStatusCodes))
	$(if $(call generated-bundle,CoreVideo),$(call install-docc-externs,CoreVideo,--c-typedefs $(CORE_VIDEO_DOCC_C_TYPES) --void-prototypes $(CORE_VIDEO_DOCC_NO_ARGS)))
	$(if $(call generated-bundle,CoreVideo),patch -f -s -F 0 -V none "$(CORE_VIDEO_STAGE)/Headers/DocCExterns.h" CoreVideo/docc-externs.patch)
	$(if $(call generated-bundle,CoreVideo),$(call install-core-video-docc-timing-and-buffers))
	$(if $(call generated-bundle,CoreVideo),$(call install-core-video-docc-constants,docc-pixel-formats.txt,DocCPixelFormats))
	$(if $(call generated-bundle,CoreVideo),$(call install-core-video-docc-constants,docc-bayer-patterns.txt,DocCBayerPatterns))
	$(if $(call generated-bundle,CoreVideo),$(call install-core-video-docc-constants,docc-status-codes.txt,DocCStatusCodes))
	$(if $(call generated-bundle,CoreVideo),$(call install-core-video-docc-enums))
	$(call installapi,-F "$(STAGE)" -fblocks \
		-install_name /System/Library/Frameworks/CoreVideo.framework/Versions/A/CoreVideo \
		-extra-public-header "$(CORE_VIDEO_STAGE)/Headers/CoreVideo.h" \
		$(if $(call generated-bundle,CoreVideo),-extra-public-header "$(CORE_VIDEO_STAGE)/Headers/DocCExterns.h" \
			-extra-public-header "$(CORE_VIDEO_STAGE)/Headers/DocCBufferExtras.h" \
			-extra-public-header "$(CORE_VIDEO_STAGE)/Headers/DocCMetalExtras.h"),$(CORE_VIDEO_STAGE)/CoreVideo.tbd,objective-c)
	mkdir -p "$(CORE_VIDEO_STAGE)/Versions/A"
	ln -s ../../CoreVideo.tbd "$(CORE_VIDEO_STAGE)/Versions/A/CoreVideo.tbd"

test-CoreVideo:
	$(call test-framework-link,CoreVideo,-framework CoreFoundation)
