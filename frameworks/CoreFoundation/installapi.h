/* CFRuntime.c declares this compiler-emitted reference for 64-bit CFSTR.
   https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/CFRuntime.c#L213-L225
   This declaration is an InstallAPI input. */
extern int __CFConstantStringClassReference[24];

/* Clang emits loads of these object pointers for macOS 10.11 and later.
   https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/clang/lib/CodeGen/CGObjC.cpp
   Unlike a public declaration, the names are inputs only to InstallAPI. */
extern const void * const __NSArray0__;
extern const void * const __NSDictionary0__;

/* Clang's constant Objective-C literals reference these objects directly.
   https://github.com/llvm/llvm-project/blob/llvmorg-23.1.0/clang/lib/CodeGen/CGObjCMac.cpp#L1125-L1184
   The layouts are irrelevant to InstallAPI. */
extern struct NSArray0 __NSArray0__struct;
extern struct NSDictionary0 __NSDictionary0__struct;
extern struct __CFBoolean __kCFBooleanFalse;
extern struct __CFBoolean __kCFBooleanTrue;

/* Nonempty constant collections reference the Objective-C classes.
   Spell the class and metaclass labels for the C-mode InstallAPI scan.
   https://github.com/llvm/llvm-project/blob/llvmorg-23.1.0/clang/lib/CodeGen/CGObjCMac.cpp#L2169-L2195 */
extern struct objc_class NSConstantArrayClass __asm("_OBJC_CLASS_$_NSConstantArray");
extern struct objc_class NSConstantArrayMetaclass __asm("_OBJC_METACLASS_$_NSConstantArray");
extern struct objc_class NSConstantDictionaryClass __asm("_OBJC_CLASS_$_NSConstantDictionary");
extern struct objc_class NSConstantDictionaryMetaclass __asm("_OBJC_METACLASS_$_NSConstantDictionary");
