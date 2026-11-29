CORE_DATA_STAGE = $(STAGE)/CoreData.framework
CORE_DATA_PUBLIC_HEADERS = NSAttributeDescription NSEntityMapping NSFetchRequestExpression NSFetchedResultsController \
	NSManagedObjectContext NSPersistentStoreCoordinator NSPersistentStoreRequest NSRelationshipDescription

CoreData: require-stage Foundation
	@test -f "$(OBJC4_INSTALL)/usr/include/objc/NSObject.h" || { echo "Set OBJC4_INSTALL to the pinned objc4 installation." >&2; exit 1; }
	$(call stage-framework-headers,CoreData,NSEntityDescription NSManagedObjectModel $(if $(call generated-bundle,CoreData),$(CORE_DATA_PUBLIC_HEADERS) DocCExterns DocCEnums DocCErrorCodes DocCInterfaces DocCCompleteProtocols))
	$(if $(call generated-bundle,CoreData),$(call install-docc-externs,CoreData))
	$(if $(call generated-bundle,CoreData),PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/CoreData.framework/Headers/CoreData.h" CoreData/docc-enums.txt \
		"$(CORE_DATA_STAGE)/Headers/DocCEnums.h")
	$(if $(call generated-bundle,CoreData),PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_constants.py \
		"$(INPUTS)/docc" CoreData "$(patsubst macosx%,%,$(SDK))" CoreData/docc-error-codes.txt \
		"$(CORE_DATA_STAGE)/Headers/DocCErrorCodes.h" --enum-bases CoreData/docc-enum-bases.txt)
	$(if $(call generated-bundle,CoreData),"$(PYTHON)" CoreData/project_interfaces.py \
		"$(GENERATED_FRAMEWORKS)/CoreData.framework/Headers/CoreData.h" "$(CORE_DATA_STAGE)/Headers/DocCInterfaces.h")
	$(if $(call generated-bundle,CoreData),PYTHONPATH="$(abspath ..)" "$(PYTHON)" -m frameworks.generate_docc_protocol_contracts \
		"$(GENERATED_FRAMEWORKS)/CoreData.framework/Headers/CoreData.h" \
		CoreData/docc-complete-protocols.txt "$(CORE_DATA_STAGE)/Headers/DocCCompleteProtocols.h" \
		--cache "$(INPUTS)/docc/cache.db" --framework coredata --sdk-version "$(patsubst macosx%,%,$(SDK))")
	$(call installapi,$(objc-installapi) -fblocks -fapplication-extension $(if $(GENERATED_FRAMEWORKS),-iframework"$(GENERATED_FRAMEWORKS)") \
		-install_name /System/Library/Frameworks/CoreData.framework/Versions/A/CoreData \
		-current_version 1526 -compatibility_version 1 \
		-extra-public-header "$(CORE_DATA_STAGE)/Headers/CoreData.h" \
		$(if $(call generated-bundle,CoreData),-extra-public-header "$(CORE_DATA_STAGE)/Headers/DocCInterfaces.h" \
			-extra-public-header "$(CORE_DATA_STAGE)/Headers/DocCExterns.h"),$(CORE_DATA_STAGE)/CoreData.tbd,objective-c)
	mkdir -p "$(CORE_DATA_STAGE)/Versions/A"
	ln -s ../../CoreData.tbd "$(CORE_DATA_STAGE)/Versions/A/CoreData.tbd"

test-CoreData:
	$(call test-sdk-link,CoreData/test.m,-fobjc-arc -framework CoreData -framework Foundation -lobjc)
	$(call test-objc-modules,CoreData)
