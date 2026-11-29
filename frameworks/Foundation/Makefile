FOUNDATION_STAGE = $(STAGE)/Foundation.framework
FOUNDATION_DOCC_HEADER_ROUTES := $(shell cat Foundation/docc-header-routes.txt)
FOUNDATION_DOCC_VOID_FUNCTIONS = NSDefaultMallocZone NSFullUserName NSHomeDirectory \
	NSOpenStepRootDirectory NSTemporaryDirectory NSUserName
FOUNDATION_DOCC_STRING_TYPES = \
	NSAttributedStringFormattingContextKey NSAttributedStringKey NSCalendarIdentifier \
	NSDistributedNotificationCenterType NSExceptionName NSFileAttributeKey NSFileAttributeType \
	NSFileProtectionType NSFileProviderServiceName NSHTTPCookiePropertyKey NSHTTPCookieStringPolicy \
	NSKeyValueChangeKey NSKeyValueOperator NSLinguisticTag NSLinguisticTagScheme NSLocaleKey \
	NSProgressFileOperationKind NSProgressKind NSProgressUserInfoKey \
	NSStreamNetworkServiceTypeValue NSStreamPropertyKey NSStreamSOCKSProxyConfiguration \
	NSStreamSOCKSProxyVersion NSStreamSocketSecurityLevel NSStringEncodingDetectionOptionsKey \
	NSStringTransform NSTextCheckingKey NSURLFileProtectionType NSURLFileResourceType NSURLResourceKey \
	NSURLThumbnailDictionaryItem NSURLUbiquitousItemDownloadingStatus NSURLUbiquitousSharedItemPermissions \
	NSURLUbiquitousSharedItemRole NSUndoManagerUserInfoKey NSUserActivityPersistentIdentifier NSValueTransformerName

Foundation: require-stage CoreFoundation-versioned-tbd
	@test -f "$(FOUNDATION_TBD)" || { echo "Set FOUNDATION_TBD to the freshly generated Foundation stub." >&2; exit 1; }
	$(call stage-framework-headers,Foundation,NSObjCRuntime NSRange NSObject NSString NSByteOrder NSPathUtilities NSArray NSSet NSDictionary NSEnumerator NSData NSError NSURL NSFileHandle NSJSONSerialization NSValue NSNumber NSDate NSCalendar NSRunLoop NSThread NSAutoreleasePool NSLock NSBundle NSUserDefaults NSUserNotification NSOperation NSSortDescriptor NSPersonNameComponents DocCInterfaces DocCEnums DocCExterns DocCClasses DocCProtocols DocCCompleteProtocols DocCOptionalProtocols DocCMembers $(FOUNDATION_DOCC_HEADER_ROUTES))
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" Foundation/project-docc-interfaces.py \
		"$(GENERATED_FRAMEWORKS)/Foundation.framework/Headers/Foundation.h" \
		"$(FOUNDATION_STAGE)/Headers/DocCInterfaces.h"
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(GENERATED_FRAMEWORKS)/Foundation.framework/Headers/Foundation.h" Foundation/docc-enums.txt \
		"$(FOUNDATION_STAGE)/Headers/DocCEnums.h"
	$(call install-docc-externs,Foundation,$(FOUNDATION_DOCC_STRING_TYPES) --void-prototypes $(FOUNDATION_DOCC_VOID_FUNCTIONS))
	$(call install-docc-classes,Foundation,DocCClasses)
	$(call install-docc-protocols,Foundation)
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" -m frameworks.generate_docc_protocol_contracts \
		"$(GENERATED_FRAMEWORKS)/Foundation.framework/Headers/Foundation.h" \
		Foundation/docc-complete-protocols.txt "$(FOUNDATION_STAGE)/Headers/DocCCompleteProtocols.h" \
		--cache "$(INPUTS)/docc/cache.db" --framework foundation --sdk-version "$(patsubst macosx%,%,$(SDK))" \
		--owner-path NSFileManagerDelegate=/documentation/foundation/filemanagerdelegate \
		--owner-path NSNetServiceBrowserDelegate=/documentation/foundation/netservicebrowserdelegate \
		--owner-path NSNetServiceDelegate=/documentation/foundation/netservicedelegate \
		--owner-path NSPortDelegate=/documentation/foundation/portdelegate \
		--owner-path NSStreamDelegate=/documentation/foundation/streamdelegate \
		--owner-path NSURLAuthenticationChallengeSender=/documentation/foundation/urlauthenticationchallengesender \
		--owner-path NSURLSessionDataDelegate=/documentation/foundation/urlsessiondatadelegate \
		--owner-path NSURLSessionDelegate=/documentation/foundation/urlsessiondelegate \
		--owner-path NSURLSessionDownloadDelegate=/documentation/foundation/urlsessiondownloaddelegate \
		--owner-path NSURLSessionStreamDelegate=/documentation/foundation/urlsessionstreamdelegate \
		--owner-path NSURLSessionTaskDelegate=/documentation/foundation/urlsessiontaskdelegate \
		--owner-path NSURLSessionWebSocketDelegate=/documentation/foundation/urlsessionwebsocketdelegate \
		--owner-path NSXMLParserDelegate=/documentation/foundation/xmlparserdelegate
	patch -f -s -F 0 -V none "$(FOUNDATION_STAGE)/Headers/DocCCompleteProtocols.h" Foundation/docc-complete-protocols.patch
	$(call install-docc-members,Foundation)
	install -m 644 "$(FOUNDATION_TBD)" "$(FOUNDATION_STAGE)/Foundation.tbd"
	patch -s -f -F 0 -V none -p1 -d "$(FOUNDATION_STAGE)" < Foundation/reexport-corefoundation.patch
	mkdir -p "$(FOUNDATION_STAGE)/Versions/C"
	ln -s ../../Foundation.tbd "$(FOUNDATION_STAGE)/Versions/C/Foundation.tbd"

.PHONY: test-Foundation-literals test-Foundation-members test-Foundation-protocols
test-Foundation: test-Foundation-literals test-Foundation-members test-Foundation-protocols
	$(call test-sdk-link,Foundation/test.m,-fobjc-arc -framework Foundation -lobjc)

# The pinned LLVM compiler does not yet emit constant Objective-C literals.
test-Foundation-literals: check-test-tools
	@set -eu; \
		work=$$(mktemp -d "$${TMPDIR:-/tmp}/foundation-literals.XXXXXX"); \
		trap 'rm -rf -- "$$work"' EXIT; \
		xcrun clang -target arm64-apple-macos15.0 -isysroot "$(SDK)" -fobjc-arc -Werror \
			--ld-path="$(dir $(CLANG))ld64.lld" \
			-nostdlib Foundation/test-literals.m -framework Foundation -lobjc -lSystem -o "$$work/test"; \
		if test "$(RUN)" = 1; then "$$work/test"; fi; \
		echo "arm64 $(@:test-%=%) link probe passed"

test-Foundation-modules:
	$(call test-objc-modules,Foundation,c++20)

test-Foundation-members:
	$(call test-sdk-link,Foundation/test-members.m,-framework Foundation -lobjc -lc++ -lc++abi, \
		-fobjc-arc -x objective-c++ -std=c++17 -fmodules -fcxx-modules -fmodules-cache-path="$$work/modules")

test-Foundation-protocols: check-test-tools
	$(call test-objc-protocols,Foundation/test-protocols.m)
