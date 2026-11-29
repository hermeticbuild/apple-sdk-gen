#pragma once

#import <Foundation/Foundation.h>

#ifdef __OBJC__
#if __has_include(<CoreData/DocCInterfaces.h>)
#include <CoreData/DocCEnums.h>
#include <CoreData/DocCErrorCodes.h>
#include <CoreData/DocCInterfaces.h>

// The delegate uses parameterized pointers to types from AppKit and Foundation.
@class NSDiffableDataSourceSnapshot<SectionIdentifierType, ItemIdentifierType>;
@class NSOrderedCollectionDifference<ObjectType>;

#include <CoreData/DocCCompleteProtocols.h>
#else
@interface NSEntityDescription : NSObject
@property (copy, nullable) NSString *name;
@end

@interface NSManagedObjectModel : NSObject
@property (strong) NSArray<NSEntityDescription *> *entities;
@end
#endif

#if __has_include(<CoreData/DocCExterns.h>)
#include <CoreData/DocCExterns.h>
#endif
#endif
