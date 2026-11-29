/* CFRuntime.c declares this compiler-emitted reference for 64-bit CFSTR.
   https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/CFRuntime.c#L213-L225
   This declaration is an InstallAPI input. */
extern int __CFConstantStringClassReference[24];

/* Clang emits loads of these object pointers for macOS 10.11 and later.
   https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/clang/lib/CodeGen/CGObjC.cpp
   Unlike a public declaration, the names are inputs only to InstallAPI. */
extern const void * const __NSArray0__;
extern const void * const __NSDictionary0__;
