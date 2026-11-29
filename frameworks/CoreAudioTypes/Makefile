INPUTS ?= $(abspath ../build/inputs)

CoreAudioTypes: require-stage
	$(call stage-local-framework,CoreAudioTypes)
	bash ../tools/fetch_docc_snapshot.sh "$(SOURCE_LOCK)" "$(INPUTS)/docc" "$(INPUTS)/downloads" --verify
	PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" CoreAudioTypes/generate_records.py "$(INPUTS)/docc" \
		>> "$(STAGE)/CoreAudioTypes.framework/Headers/CoreAudioTypes.h"

test-CoreAudioTypes:
	$(call test-framework-headers,CoreAudioTypes)
