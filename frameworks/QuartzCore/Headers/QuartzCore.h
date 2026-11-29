#pragma once

#ifdef __OBJC__
#import <Foundation/Foundation.h>

@interface CALayer : NSObject
+ (instancetype)layer;
@property (strong) id contents;
@end

#if __has_include(<QuartzCore/DocCExterns.h>)
#include <QuartzCore/DocCExterns.h>
#endif
#endif
