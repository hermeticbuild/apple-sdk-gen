DOCC_CACHE ?= $(abspath ../build/inputs/docc)

CoreAudioTypes: require-stage
	$(call stage-local-framework,CoreAudioTypes)
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" CoreAudioTypes/generate_records.py "$(DOCC_CACHE)" \
		>> "$(STAGE)/CoreAudioTypes.framework/Headers/CoreAudioTypes.h"

test-CoreAudioTypes:
	$(call test-framework-headers,CoreAudioTypes)
