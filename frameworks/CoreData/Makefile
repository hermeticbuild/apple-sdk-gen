CORE_DATA_STAGE = $(STAGE)/CoreData.framework

CoreData: require-stage Foundation
	@test -f "$(OBJC4_INSTALL)/usr/include/objc/NSObject.h" || { echo "Set OBJC4_INSTALL to the pinned objc4 installation." >&2; exit 1; }
	$(call stage-framework-headers,CoreData,NSEntityDescription NSManagedObjectModel $(if $(call generated-bundle,CoreData),DocCExterns DocCEnums))
	$(if $(call generated-bundle,CoreData),$(call install-docc-externs,CoreData))
	$(if $(call generated-bundle,CoreData),PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/CoreData.framework/Headers/CoreData.h" CoreData/docc-enums.txt \
		"$(CORE_DATA_STAGE)/Headers/DocCEnums.h")
	$(call installapi,$(objc-installapi) \
		-install_name /System/Library/Frameworks/CoreData.framework/CoreData \
		-extra-public-header "$(CORE_DATA_STAGE)/Headers/CoreData.h" \
		$(if $(call generated-bundle,CoreData),-extra-public-header "$(CORE_DATA_STAGE)/Headers/DocCExterns.h"),$(CORE_DATA_STAGE)/CoreData.tbd,objective-c)
