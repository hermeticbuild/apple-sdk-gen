"""Compare the public frameworks of two macOS SDKs."""

# Clang consults these even with an explicit sysroot and -nostdinc.
CLANG_ENV_IGNORED = {"CCC_OVERRIDE_OPTIONS", "CPATH", "C_INCLUDE_PATH", "CPLUS_INCLUDE_PATH",
                     "OBJC_INCLUDE_PATH", "OBJCPLUS_INCLUDE_PATH"}
