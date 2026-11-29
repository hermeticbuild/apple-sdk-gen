#pragma once

#include <QuartzCore/CABase.h>

#if __has_include(<QuartzCore/DocCCRecords.h>)
#include <Foundation/NSGeometry.h>
#include <stdbool.h>

#if __has_include(<CoreGraphics/CGAffineTransform.h>)
#include <CoreGraphics/CGAffineTransform.h>
#else
typedef struct CGAffineTransform CGAffineTransform;
#endif

#include <QuartzCore/DocCCRecords.h>
#include <QuartzCore/DocCCExterns.h>
#endif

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
