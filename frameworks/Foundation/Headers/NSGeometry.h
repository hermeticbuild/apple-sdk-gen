#pragma once

#include <CoreFoundation/CFBase.h>

#if __has_include(<CoreGraphics/CGGeometry.h>)
#include <CoreGraphics/CGGeometry.h>
#else
/* Support the standalone Foundation and Cocoa recipes without a graphics layer. */
typedef double CGFloat;
typedef struct CGPoint { CGFloat x, y; } CGPoint;
typedef struct CGSize { CGFloat width, height; } CGSize;
typedef struct CGRect { CGPoint origin; CGSize size; } CGRect;
#endif

typedef CGPoint NSPoint;
typedef CGSize NSSize;
typedef CGRect NSRect;
typedef NSPoint *NSPointPointer;
typedef NSPoint *NSPointArray;
typedef NSSize *NSSizePointer;
typedef NSSize *NSSizeArray;
typedef NSRect *NSRectPointer;
typedef NSRect *NSRectArray;

typedef struct NSEdgeInsets {
    CGFloat top;
    CGFloat left;
    CGFloat bottom;
    CGFloat right;
} NSEdgeInsets;

CF_EXTERN_C_BEGIN
CF_EXPORT const NSPoint NSZeroPoint;
CF_EXPORT const NSRect NSZeroRect;
CF_EXTERN_C_END

static inline NSPoint NSMakePoint(CGFloat x, CGFloat y) {
    NSPoint point = {x, y};
    return point;
}

static inline NSSize NSMakeSize(CGFloat width, CGFloat height) {
    NSSize size = {width, height};
    return size;
}

static inline NSRect NSMakeRect(CGFloat x, CGFloat y, CGFloat width, CGFloat height) {
    NSRect rect = {{x, y}, {width, height}};
    return rect;
}

static inline CGFloat NSMinX(NSRect rect) {
    return rect.origin.x;
}

static inline CGFloat NSMinY(NSRect rect) {
    return rect.origin.y;
}

static inline CGFloat NSMidX(NSRect rect) {
    return rect.origin.x + rect.size.width / 2;
}

static inline CGFloat NSMidY(NSRect rect) {
    return rect.origin.y + rect.size.height / 2;
}

static inline CGFloat NSMaxX(NSRect rect) {
    return rect.origin.x + rect.size.width;
}

static inline CGFloat NSMaxY(NSRect rect) {
    return rect.origin.y + rect.size.height;
}

static inline CGFloat NSWidth(NSRect rect) {
    return rect.size.width;
}

static inline CGFloat NSHeight(NSRect rect) {
    return rect.size.height;
}

static inline NSRect NSRectFromCGRect(CGRect rect) { return rect; }
static inline CGRect NSRectToCGRect(NSRect rect) { return rect; }
static inline NSPoint NSPointFromCGPoint(CGPoint point) { return point; }
static inline CGPoint NSPointToCGPoint(NSPoint point) { return point; }
static inline NSSize NSSizeFromCGSize(CGSize size) { return size; }
static inline CGSize NSSizeToCGSize(NSSize size) { return size; }

static inline NSEdgeInsets NSEdgeInsetsMake(CGFloat top, CGFloat left, CGFloat bottom, CGFloat right) {
    NSEdgeInsets insets = {top, left, bottom, right};
    return insets;
}
