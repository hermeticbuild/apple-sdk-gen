AV_FOUNDATION_STAGE = $(STAGE)/AVFoundation.framework
AV_FOUNDATION_PROJECTED_HEADERS = AVAssetExportSession AVAssetImageGenerator AVAssetResourceLoader \
	AVComposition AVMetadataItem AVPlayer AVPlayerItem AVSampleBufferRenderSynchronizer
AV_FOUNDATION_PUBLIC_HEADERS = AVAssetCache AVAudioMix AVCapturePhotoOutput AVContentKeySession AVError \
	AVMediaSelectionGroup AVPlayerInterstitialEventController AVPlayerItemOutput AVPlayerItemTrack \
	AVRouteDetector AVSampleBufferAudioRenderer AVSampleBufferDisplayLayer AVSampleBufferVideoRenderer \
	AVVideoPerformanceMetrics
AV_FOUNDATION_STRING_TYPES = AVAssetWriterInputMediaDataLocation AVAudioTimePitchAlgorithm AVCaptionConversionAdjustmentType \
	AVCaptionConversionWarningType AVCaptionSettingsKey AVCaptureDeviceType \
	AVCaptureReactionType AVCaptureSceneMonitoringStatus AVContentKeyRequestRetryReason \
	AVContentKeySessionServerPlaybackContextOption AVContentKeySystem AVCoordinatedPlaybackSuspensionReason \
	AVFileTypeProfile AVLayerVideoGravity AVMediaCharacteristic \
	AVMetadataExtraAttributeKey AVMetadataFormat AVMetadataIdentifier \
	AVMetadataKey AVMetadataKeySpace AVMetadataObjectType \
	AVOutputSettingsPreset AVPlayerIntegratedTimelineSnapshotsOutOfSyncReason AVPlayerInterstitialEventCue \
	AVPlayerItemLegibleOutputTextStylingResolution AVPlayerRateDidChangeReason AVPlayerWaitingReason \
	AVSemanticSegmentationMatteType AVSpatialCaptureDiscomfortReason AVTrackAssociationType \
	AVVideoApertureMode AVVideoCompositionPerFrameHDRDisplayMetadataPolicy AVVideoRange

AVFoundation: require-stage CoreMedia CoreGraphics Foundation
	$(call stage-framework-headers,AVFoundation,AVAsset AVAssetTrack AVAssetReader AVAssetReaderOutput AVAssetWriter AVAssetWriterInput AVCaptureDevice AVCaptureInput AVCaptureOutput AVCaptureSession AVCaptureVideoDataOutput AVMediaFormat AVVideoSettings $(AV_FOUNDATION_PROJECTED_HEADERS) $(AV_FOUNDATION_PUBLIC_HEADERS) DocCCaptureRecords DocCEnums DocCExterns DocCInterfaces DocCProtocols)
	$(call install-docc-externs,AVFoundation,$(AV_FOUNDATION_STRING_TYPES))
	$(call install-docc-protocols,AVFoundation,--complete)
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/AVFoundation.framework/Headers/AVFoundation.h" \
		AVFoundation/docc-enums.txt "$(AV_FOUNDATION_STAGE)/Headers/DocCEnums.h" --verified-only
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_records.py "$(INPUTS)/docc" \
		AVFoundation AVCaptionDimension AVCaptionPoint AVCaptionSize AVCaptureTimecode > "$(AV_FOUNDATION_STAGE)/Headers/DocCCaptureRecords.h"
	"$(PYTHON)" generate_docc_interfaces.py \
		"$(GENERATED_FRAMEWORKS)/AVFoundation.framework/Headers/AVFoundation.h" \
		AVFoundation/docc-interfaces.txt "$(AV_FOUNDATION_STAGE)/Headers/DocCInterfaces.h"
	$(call installapi,$(objc-installapi) -fblocks \
		-install_name /System/Library/Frameworks/AVFoundation.framework/Versions/A/AVFoundation \
		-extra-public-header "$(AV_FOUNDATION_STAGE)/Headers/AVFoundation.h" \
		-extra-public-header "$(AV_FOUNDATION_STAGE)/Headers/DocCInterfaces.h" \
		-extra-public-header "$(AV_FOUNDATION_STAGE)/Headers/DocCExterns.h",$(AV_FOUNDATION_STAGE)/AVFoundation.tbd,objective-c)
	mkdir -p "$(AV_FOUNDATION_STAGE)/Versions/A"
	ln -s ../../AVFoundation.tbd "$(AV_FOUNDATION_STAGE)/Versions/A/AVFoundation.tbd"

test-AVFoundation:
	$(call test-sdk-link,AVFoundation/test.m,-framework AVFoundation -framework CoreMedia -framework CoreVideo -framework Foundation -lobjc,-fobjc-arc)
