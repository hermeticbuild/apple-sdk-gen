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

AUDIO_TOOLBOX_PUBLIC_HEADERS = AudioCodec AudioComponent AudioConverter AudioFile AudioFormat \
	AudioSession AudioUnitProperties ExtendedAudioFile

AudioToolbox: require-stage
	$(call stage-framework-headers,AudioToolbox,$(if $(call generated-bundle,AudioToolbox),DocCEnums DocCObjCEnums DocCExterns DocCRecords DocCRecordFunctions DocCAudioUnit DocCBusType DocCInterfaces DocCProtocols AUAudioUnit AUParameters $(AUDIO_TOOLBOX_PUBLIC_HEADERS)))
	$(if $(call generated-bundle,AudioToolbox),$(call install-audio-docc-enums,AudioToolbox))
	$(if $(call generated-bundle,AudioToolbox),$(call install-audio-docc-objc-enums,AudioToolbox))
	$(call write-tbd,AudioToolbox,AudioToolbox/exports.list)
	$(if $(call generated-bundle,AudioToolbox),$(call install-docc-protocols,AudioToolbox,--complete))
	$(if $(call generated-bundle,AudioToolbox),$(call install-docc-externs,AudioToolbox,--c-typedefs $(AUDIO_TOOLBOX_C_TYPES) \
		--void-block-prototypes AudioServicesPlayAlertSoundWithCompletion AudioServicesPlaySystemSoundWithCompletion))
	$(if $(call generated-bundle,AudioToolbox),PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_records.py \
		"$(INPUTS)/docc" AudioToolbox $(shell cat AudioToolbox/docc-records.txt) \
		> "$(STAGE)/AudioToolbox.framework/Headers/DocCRecords.h")
	$(if $(call generated-bundle,AudioToolbox),"$(PYTHON)" generate_docc_externs.py \
		"$(GENERATED_FRAMEWORKS)/AudioToolbox.framework/Headers/AudioToolbox.h" \
		AudioToolbox/docc-record-functions.txt "$(STAGE)/AudioToolbox.framework/Headers/DocCRecordFunctions.h")
	$(if $(call generated-bundle,AudioToolbox),PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/AudioToolbox.framework/Headers/AudioToolbox.h" AudioToolbox/docc-bus-type.txt "$(STAGE)/AudioToolbox.framework/Headers/DocCBusType.h")
	$(if $(call generated-bundle,AudioToolbox),"$(PYTHON)" generate_docc_interfaces.py \
		"$(GENERATED_FRAMEWORKS)/AudioToolbox.framework/Headers/AudioToolbox.h" AudioToolbox/docc-interfaces.txt "$(STAGE)/AudioToolbox.framework/Headers/DocCInterfaces.h")
	$(if $(call generated-bundle,AudioToolbox),"$(PYTHON)" AudioToolbox/project_audio_unit.py \
		"$(GENERATED_FRAMEWORKS)/AudioToolbox.framework/Headers/AudioToolbox.h" "$(STAGE)/AudioToolbox.framework/Headers/DocCAudioUnit.h")
	$(if $(call generated-bundle,AudioToolbox),$(call merge-generated-stub,AudioToolbox))

test-AudioToolbox:
	$(call test-framework-link,AudioToolbox)
	$(if $(and $(wildcard $(SDK)/System/Library/Frameworks/AVFAudio.framework),$(wildcard $(SDK)/System/Library/Frameworks/AudioToolbox.framework/Headers/AUAudioUnit.h)),$(call test-sdk-link,AudioToolbox/test-unit.m,-framework AudioToolbox -framework AVFAudio -framework Foundation -lobjc,-fblocks -fobjc-arc))
