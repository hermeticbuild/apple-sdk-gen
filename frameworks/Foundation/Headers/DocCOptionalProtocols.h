#pragma once

/* Objective-C declarations and Swift nullability from the pinned DocC catalog.
 * See Foundation/provenance.md for requirement and type evidence. */

NS_ASSUME_NONNULL_BEGIN

@protocol NSFilePresenter <NSObject>
@required
@property (copy, readonly, nullable) NSURL *presentedItemURL;
@property (retain, readonly) NSOperationQueue *presentedItemOperationQueue;

@optional
@property (copy, readonly, nullable) NSURL *primaryPresentedItemURL API_AVAILABLE(macos(10.8));
@property (strong, readonly) NSSet<NSURLResourceKey> * _Nonnull observedPresentedItemUbiquityAttributes
    __attribute__((availability(macos, introduced=10.13)));
- (void)accommodatePresentedItemDeletionWithCompletionHandler:(void (^)(NSError * _Nullable))completionHandler;
- (void)accommodatePresentedItemEvictionWithCompletionHandler:(void (^)(NSError * _Nullable))completionHandler
    API_AVAILABLE(macos(14.4));
- (void)accommodatePresentedSubitemDeletionAtURL:(NSURL *)url
                              completionHandler:(void (^)(NSError * _Nullable))completionHandler;
- (void)presentedItemDidChange;
- (void)presentedItemDidChangeUbiquityAttributes:(NSSet<NSURLResourceKey> *)attributes API_AVAILABLE(macos(10.13));
- (void)presentedItemDidGainVersion:(NSFileVersion *)version;
- (void)presentedItemDidLoseVersion:(NSFileVersion *)version;
- (void)presentedItemDidMoveToURL:(NSURL *)newURL;
- (void)presentedItemDidResolveConflictVersion:(NSFileVersion *)version;
- (void)presentedSubitemAtURL:(NSURL *)url didGainVersion:(NSFileVersion *)version;
- (void)presentedSubitemAtURL:(NSURL *)url didLoseVersion:(NSFileVersion *)version;
- (void)presentedSubitemAtURL:(NSURL *)oldURL didMoveToURL:(NSURL *)newURL;
- (void)presentedSubitemAtURL:(NSURL *)url didResolveConflictVersion:(NSFileVersion *)version;
- (void)presentedSubitemDidAppearAtURL:(NSURL *)url;
- (void)presentedSubitemDidChangeAtURL:(NSURL *)url;
- (void)relinquishPresentedItemToReader:(void (^)(void (^ _Nullable)(void)))reader;
- (void)relinquishPresentedItemToWriter:(void (^)(void (^ _Nullable)(void)))writer;
- (void)savePresentedItemChangesWithCompletionHandler:(void (^)(NSError * _Nullable))completionHandler;
@end

@protocol NSMachPortDelegate <NSPortDelegate>
@optional
- (void)handleMachMessage:(void *)message;
@end

@protocol NSMetadataQueryDelegate <NSObject>
@optional
- (id)metadataQuery:(NSMetadataQuery *)query replacementObjectForResultObject:(NSMetadataItem *)result;
- (id)metadataQuery:(NSMetadataQuery *)query replacementValueForAttribute:(NSString *)attribute value:(id)value;
@end

API_AVAILABLE(macos(26.4))
@protocol NSPredicateValidating <NSObject>
@optional
- (BOOL)visitPredicate:(NSPredicate *)predicate error:(NSError * _Nullable * _Nullable)error;
- (BOOL)visitOperatorType:(NSPredicateOperatorType)operatorType error:(NSError * _Nullable * _Nullable)error;
- (BOOL)visitExpression:(NSExpression *)expression error:(NSError * _Nullable * _Nullable)error;
- (BOOL)visitExpressionKeyPath:(NSExpression *)expression
                         scope:(NSString * _Nullable)scope
                           key:(NSString * _Nullable)key
                         error:(NSError * _Nullable * _Nullable)error;
@end

typedef uint64_t NSTextCheckingTypes;

@protocol NSSpellServerDelegate <NSObject>
@optional
- (nullable NSArray<NSTextCheckingResult *> *)spellServer:(NSSpellServer *)sender
                                              checkString:(NSString *)stringToCheck
                                                   offset:(NSUInteger)offset
                                                    types:(NSTextCheckingTypes)checkingTypes
                                                  options:(nullable NSDictionary<NSString *, id> *)options
                                              orthography:(nullable NSOrthography *)orthography
                                                wordCount:(NSInteger *)wordCount API_AVAILABLE(macos(10.6));
- (NSRange)spellServer:(NSSpellServer *)sender
    checkGrammarInString:(NSString *)stringToCheck
                language:(nullable NSString *)language
                 details:(NSArray<NSDictionary<NSString *, id> *> * _Nullable * _Nullable)details
    API_AVAILABLE(macos(10.5));
- (void)spellServer:(NSSpellServer *)sender didForgetWord:(NSString *)word inLanguage:(NSString *)language;
- (void)spellServer:(NSSpellServer *)sender didLearnWord:(NSString *)word inLanguage:(NSString *)language;
- (NSRange)spellServer:(NSSpellServer *)sender
    findMisspelledWordInString:(NSString *)stringToCheck
                      language:(NSString *)language
                     wordCount:(NSInteger *)wordCount
                     countOnly:(BOOL)countOnly;
- (void)spellServer:(NSSpellServer *)sender
     recordResponse:(NSUInteger)response
       toCorrection:(NSString *)correction
            forWord:(NSString *)word
           language:(NSString *)language API_AVAILABLE(macos(10.7));
- (nullable NSArray<NSString *> *)spellServer:(NSSpellServer *)sender
        suggestCompletionsForPartialWordRange:(NSRange)range
                                     inString:(NSString *)string
                                     language:(NSString *)language;
- (nullable NSArray<NSString *> *)spellServer:(NSSpellServer *)sender
                         suggestGuessesForWord:(NSString *)word
                                    inLanguage:(NSString *)language;
@end

NS_ASSUME_NONNULL_END
