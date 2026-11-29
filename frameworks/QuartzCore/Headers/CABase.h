#pragma once

#include <CoreFoundation/CFDate.h>

CF_EXTERN_C_BEGIN
CF_EXPORT CFTimeInterval CACurrentMediaTime(void) API_AVAILABLE(macos(10.5));
CF_EXTERN_C_END
