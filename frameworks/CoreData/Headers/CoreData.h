#pragma once

#import <Foundation/Foundation.h>

#ifdef __OBJC__
#if __has_include(<CoreData/DocCInterfaces.h>)
#include <CoreData/DocCEnums.h>
#include <CoreData/DocCErrorCodes.h>
#include <CoreData/DocCInterfaces.h>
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
