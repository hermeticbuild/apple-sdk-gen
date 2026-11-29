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

#if __has_include(<QuartzCore/DocCExterns.h>)
#include <QuartzCore/DocCExterns.h>
#endif
#if __has_include(<QuartzCore/DocCEnums.h>)
#include <QuartzCore/DocCEnums.h>
#endif

#if __has_include(<QuartzCore/DocCInterfaces.h>) && \
    __has_include(<CoreGraphics/CoreGraphics.h>) && __has_include(<CoreVideo/CVBase.h>) && \
    __has_include(<Metal/Metal.h>) && __has_include(<OpenGL/CGLTypes.h>)
#import <CoreGraphics/CoreGraphics.h>
#import <CoreVideo/CVBase.h>
#import <Metal/Metal.h>
#import <OpenGL/CGLTypes.h>
#include <mach/port.h>
#include <QuartzCore/DocCInterfaces.h>
#else
@interface CALayer : NSObject
+ (instancetype)layer;
@property (strong) id contents;
@end
#endif
#endif
