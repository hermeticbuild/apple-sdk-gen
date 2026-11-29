QUARTZ_CORE_STAGE = $(STAGE)/QuartzCore.framework
QUARTZ_CORE_COMPLETE_INPUTS = $(and $(call generated-bundle,QuartzCore),$(call generated-bundle,CoreGraphics),$(call generated-bundle,CoreVideo),$(call generated-bundle,Metal))
QUARTZ_CORE_INTERFACE_HEADERS = CAAnimation CAConstraintLayoutManager CADisplayLink CAMetalDisplayLink \
	CAMetalLayer CAOpenGLLayer CARenderer CATextLayer CATransaction DocCInterfaces
QUARTZ_CORE_DOCC_STRING_TYPES = \
	CAAnimationCalculationMode CAAnimationRotationMode CADynamicRange \
	CAEmitterLayerEmitterMode CAEmitterLayerEmitterShape CAEmitterLayerRenderMode CAGradientLayerType \
	CALayerContentsFilter CALayerContentsFormat CALayerContentsGravity CALayerCornerCurve \
	CAMediaTimingFillMode CAMediaTimingFunctionName CAScrollLayerScrollMode \
	CAShapeLayerFillRule CAShapeLayerLineCap CAShapeLayerLineJoin CATextLayerAlignmentMode \
	CATextLayerTruncationMode CAToneMapMode CATransitionSubtype CATransitionType CAValueFunctionName

define install-quartz-core-docc-c
	bash ../tools/fetch_docc_snapshot.sh "$(SOURCE_LOCK)" "$(INPUTS)/docc" "$(INPUTS)/downloads" --verify
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_records.py "$(INPUTS)/docc" QuartzCore \
		CAFrameRateRange CATransform3D > "$(QUARTZ_CORE_STAGE)/Headers/DocCCRecords.h"
	"$(PYTHON)" generate_docc_externs.py \
		"$(GENERATED_FRAMEWORKS)/QuartzCore.framework/Headers/QuartzCore.h" \
		QuartzCore/docc-c-externs.txt "$(QUARTZ_CORE_STAGE)/Headers/DocCCExterns.h"
endef

define install-quartz-core-docc-enums
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/QuartzCore.framework/Headers/QuartzCore.h" \
		QuartzCore/docc-enums.txt "$(QUARTZ_CORE_STAGE)/Headers/DocCEnums.h"
endef

define install-quartz-core-docc-interfaces
	"$(PYTHON)" generate_docc_interfaces.py \
		"$(GENERATED_FRAMEWORKS)/QuartzCore.framework/Headers/QuartzCore.h" \
		QuartzCore/docc-interfaces.txt "$(QUARTZ_CORE_STAGE)/Headers/DocCInterfaces.h"
	patch -s -f -F 0 -V none "$(QUARTZ_CORE_STAGE)/Headers/DocCInterfaces.h" QuartzCore/docc-interfaces.patch
endef

QuartzCore: require-stage Foundation $(if $(QUARTZ_CORE_COMPLETE_INPUTS),CoreGraphics CoreVideo OpenGL)
	$(call stage-framework-headers,QuartzCore,CABase CALayer \
		$(if $(call generated-bundle,QuartzCore),CAFrameRateRange CATransform3D DocCCRecords DocCCExterns DocCEnums DocCExterns) \
		$(if $(QUARTZ_CORE_COMPLETE_INPUTS),$(QUARTZ_CORE_INTERFACE_HEADERS)))
	$(if $(call generated-bundle,QuartzCore),$(call install-docc-externs,QuartzCore,$(QUARTZ_CORE_DOCC_STRING_TYPES)))
	$(if $(call generated-bundle,QuartzCore),$(call install-quartz-core-docc-c))
	$(if $(call generated-bundle,QuartzCore),$(call install-quartz-core-docc-enums))
	$(if $(QUARTZ_CORE_COMPLETE_INPUTS),$(call install-quartz-core-docc-interfaces))
	$(call installapi,$(objc-installapi) \
		$(if $(QUARTZ_CORE_COMPLETE_INPUTS),-iframework"$(GENERATED_FRAMEWORKS)") \
		-install_name /System/Library/Frameworks/QuartzCore.framework/Versions/A/QuartzCore \
		-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/QuartzCore.h" \
		-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/CABase.h" \
		$(if $(QUARTZ_CORE_COMPLETE_INPUTS),-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/DocCInterfaces.h") \
		$(if $(call generated-bundle,QuartzCore),-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/DocCCExterns.h") \
		$(if $(call generated-bundle,QuartzCore),-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/DocCExterns.h"),$(QUARTZ_CORE_STAGE)/QuartzCore.tbd,objective-c)
	mkdir -p "$(QUARTZ_CORE_STAGE)/Versions/A"
	ln -s ../../QuartzCore.tbd "$(QUARTZ_CORE_STAGE)/Versions/A/QuartzCore.tbd"

test-QuartzCore:
	$(call test-sdk-link,QuartzCore/test.m,-framework QuartzCore -framework Foundation -lobjc,-fobjc-arc)
