#pragma once

#ifdef __OBJC__
#import <Foundation/NSAffineTransform.h>

@interface NSAffineTransform (AppKitGraphicsContext)
- (void)concat API_AVAILABLE(macos(10.0)) API_UNAVAILABLE(macCatalyst);
- (void)set API_AVAILABLE(macos(10.0)) API_UNAVAILABLE(macCatalyst);
@end
#endif
