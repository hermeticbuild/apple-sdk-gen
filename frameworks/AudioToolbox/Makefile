AUDIO_TOOLBOX_C_TYPES = AudioCodec AudioCodecPropertyID AudioConverterPropertyID \
	AudioConverterRef AudioFileComponent AudioFileComponentPropertyID \
	AudioFileID AudioFilePropertyID AudioFileStreamID \
	AudioFileStreamPropertyID AudioFormatPropertyID AudioQueueParameterID \
	AudioQueueParameterValue AudioQueueProcessingTapRef AudioQueuePropertyID \
	AudioQueueRef AudioQueueTimelineRef AudioServicesPropertyID \
	AudioUnit AudioUnitElement AudioUnitParameterID \
	AudioUnitParameterValue AudioUnitPropertyID AudioUnitScope \
	AUParameterListenerRef AUGraph AUNode \
	CAClockRef ExtAudioFilePropertyID ExtAudioFileRef \
	MusicDeviceComponent MusicDeviceGroupID MusicDeviceInstrumentID \
	MusicEventIterator MusicEventType MusicPlayer \
	MusicSequence MusicTimeStamp MusicTrack \
	NoteInstanceID SystemSoundID

AudioToolbox: require-stage
	$(call stage-framework-headers,AudioToolbox,$(if $(call generated-bundle,AudioToolbox),DocCEnums DocCExterns))
	$(if $(call generated-bundle,AudioToolbox),$(call install-audio-docc-enums,AudioToolbox))
	$(call write-tbd,AudioToolbox,AudioToolbox/exports.list)
	$(if $(call generated-bundle,AudioToolbox),$(call install-docc-externs,AudioToolbox,--c-typedefs $(AUDIO_TOOLBOX_C_TYPES) \
		--void-block-prototypes AudioServicesPlayAlertSoundWithCompletion AudioServicesPlaySystemSoundWithCompletion))
	$(if $(call generated-bundle,AudioToolbox),$(call merge-generated-stub,AudioToolbox))

test-AudioToolbox:
	$(call test-framework-link,AudioToolbox)
