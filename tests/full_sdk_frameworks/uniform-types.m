#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>

int main(void) {
    @autoreleasepool {
        UTType *type = [UTType typeWithFilenameExtension:@"txt"];
        NSSet<UTType *> *parents = type.supertypes;
        return parents == nil || ![type conformsToType:type];
    }
}
