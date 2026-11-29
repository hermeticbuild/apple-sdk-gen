#pragma once

#include <CoreMedia/CoreMedia.h>

// https://developer.apple.com/documentation/coremedia/cmtagcollection?language=objc
// https://developer.apple.com/documentation/coremedia/tag-values?language=objc
typedef struct OpaqueCMTagCollection *CMMutableTagCollectionRef API_AVAILABLE(macos(14.0));
typedef void (*CMTagCollectionApplierFunction)(CMTag tag, void *context) API_AVAILABLE(macos(14.0));
typedef Boolean (*CMTagCollectionTagFilterFunction)(CMTag tag, void *context) API_AVAILABLE(macos(14.0));

CF_EXTERN_C_BEGIN

CF_EXPORT OSStatus CMTagCollectionAddTag(
    CMMutableTagCollectionRef tagCollection,
    CMTag tagToAdd) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionAddTagsFromArray(
    CMMutableTagCollectionRef tagCollection,
    CMTag *tags,
    CMItemCount tagCount) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionAddTagsFromCollection(
    CMMutableTagCollectionRef tagCollection,
    CMTagCollectionRef collectionWithTagsToAdd) API_AVAILABLE(macos(14.0));
CF_EXPORT void CMTagCollectionApply(
    CMTagCollectionRef tagCollection,
    CMTagCollectionApplierFunction applier,
    void *context) API_AVAILABLE(macos(14.0));
CF_EXPORT CMTag CMTagCollectionApplyUntil(
    CMTagCollectionRef tagCollection,
    CMTagCollectionTagFilterFunction applier,
    void *context) API_AVAILABLE(macos(14.0));
CF_EXPORT Boolean CMTagCollectionContainsCategory(
    CMTagCollectionRef tagCollection,
    CMTagCategory category) API_AVAILABLE(macos(14.0));
CF_EXPORT Boolean CMTagCollectionContainsSpecifiedTags(
    CMTagCollectionRef tagCollection,
    const CMTag *containedTags,
    CMItemCount containedTagCount) API_AVAILABLE(macos(14.0));
CF_EXPORT Boolean CMTagCollectionContainsTag(
    CMTagCollectionRef tagCollection,
    CMTag tag) API_AVAILABLE(macos(14.0));
CF_EXPORT Boolean CMTagCollectionContainsTagsOfCollection(
    CMTagCollectionRef tagCollection,
    CMTagCollectionRef containedTagCollection) API_AVAILABLE(macos(14.0));
CF_EXPORT CFDataRef CMTagCollectionCopyAsData(
    CMTagCollectionRef tagCollection,
    CFAllocatorRef allocator) CF_RETURNS_RETAINED API_AVAILABLE(macos(14.0));
CF_EXPORT CFDictionaryRef CMTagCollectionCopyAsDictionary(
    CMTagCollectionRef tagCollection,
    CFAllocatorRef allocator) CF_RETURNS_RETAINED API_AVAILABLE(macos(14.0));
CF_EXPORT CFStringRef CMTagCollectionCopyDescription(
    CFAllocatorRef allocator,
    CMTagCollectionRef tagCollection) CF_RETURNS_RETAINED API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCopyTagsOfCategories(
    CFAllocatorRef allocator,
    CMTagCollectionRef tagCollection,
    const CMTagCategory *categories,
    CMItemCount categoriesCount,
    CMTagCollectionRef *collectionWithTagsOfCategories) API_AVAILABLE(macos(14.0));
CF_EXPORT CMItemCount CMTagCollectionCountTagsWithFilterFunction(
    CMTagCollectionRef tagCollection,
    CMTagCollectionTagFilterFunction filterApplier,
    void *context) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreate(
    CFAllocatorRef allocator,
    const CMTag *tags,
    CMItemCount tagCount,
    CMTagCollectionRef *newCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateCopy(
    CMTagCollectionRef tagCollection,
    CFAllocatorRef allocator,
    CMTagCollectionRef *newCollectionCopyOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateDifference(
    CMTagCollectionRef tagCollectionMinuend,
    CMTagCollectionRef tagCollectionSubtrahend,
    CMTagCollectionRef *tagCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateExclusiveOr(
    CMTagCollectionRef tagCollection1,
    CMTagCollectionRef tagCollection2,
    CMTagCollectionRef *tagCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateFromData(
    CFDataRef data,
    CFAllocatorRef allocator,
    CMTagCollectionRef *newCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateFromDictionary(
    CFDictionaryRef dict,
    CFAllocatorRef allocator,
    CMTagCollectionRef *newCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateIntersection(
    CMTagCollectionRef tagCollection1,
    CMTagCollectionRef tagCollection2,
    CMTagCollectionRef *tagCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateMutable(
    CFAllocatorRef allocator,
    CFIndex capacity,
    CMMutableTagCollectionRef *newMutableCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateMutableCopy(
    CMTagCollectionRef tagCollection,
    CFAllocatorRef allocator,
    CMMutableTagCollectionRef *newMutableCollectionCopyOut) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionCreateUnion(
    CMTagCollectionRef tagCollection1,
    CMTagCollectionRef tagCollection2,
    CMTagCollectionRef *tagCollectionOut) API_AVAILABLE(macos(14.0));
CF_EXPORT CMItemCount CMTagCollectionGetCount(CMTagCollectionRef tagCollection) API_AVAILABLE(macos(14.0));
CF_EXPORT CMItemCount CMTagCollectionGetCountOfCategory(
    CMTagCollectionRef tagCollection,
    CMTagCategory category) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionGetTags(
    CMTagCollectionRef tagCollection,
    CMTag *tagBuffer,
    CMItemCount tagBufferCount,
    CMItemCount *numberOfTagsCopied) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionGetTagsWithCategory(
    CMTagCollectionRef tagCollection,
    CMTagCategory category,
    CMTag *tagBuffer,
    CMItemCount tagBufferCount,
    CMItemCount *numberOfTagsCopied) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionGetTagsWithFilterFunction(
    CMTagCollectionRef tagCollection,
    CMTag *tagBuffer,
    CMItemCount tagBufferCount,
    CMItemCount *numberOfTagsCopied,
    CMTagCollectionTagFilterFunction filter,
    void *context) API_AVAILABLE(macos(14.0));
CF_EXPORT CFTypeID CMTagCollectionGetTypeID(void) API_AVAILABLE(macos(14.0));
CF_EXPORT Boolean CMTagCollectionIsEmpty(CMTagCollectionRef tagCollection) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionRemoveAllTags(
    CMMutableTagCollectionRef tagCollection) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionRemoveAllTagsOfCategory(
    CMMutableTagCollectionRef tagCollection,
    CMTagCategory category) API_AVAILABLE(macos(14.0));
CF_EXPORT OSStatus CMTagCollectionRemoveTag(
    CMMutableTagCollectionRef tagCollection,
    CMTag tagToRemove) API_AVAILABLE(macos(14.0));
CF_EXPORT CFStringRef const kCMTagCollectionTagsArrayKey API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagMediaSubTypeMebx API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagMediaTypeAudio API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagMediaTypeMetadata API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagMediaTypeVideo API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagPackingTypeNone API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagPackingTypeOverUnder API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagPackingTypeSideBySide API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagProjectionTypeEquirectangular API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagProjectionTypeFisheye API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagProjectionTypeRectangular API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagStereoInterpretationOrderReversed API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagStereoLeftAndRightEye API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagStereoLeftEye API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagStereoNone API_AVAILABLE(macos(14.0));
CF_EXPORT const CMTag kCMTagStereoRightEye API_AVAILABLE(macos(14.0));

CF_EXTERN_C_END
