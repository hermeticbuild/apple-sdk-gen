#pragma once

#include <CoreFoundation/CFByteOrder.h>

enum {
    NS_UnknownByteOrder = CFByteOrderUnknown,
    NS_LittleEndian = CFByteOrderLittleEndian,
    NS_BigEndian = CFByteOrderBigEndian,
};

static inline long NSHostByteOrder(void) {
    return CFByteOrderGetCurrent();
}

static inline unsigned short NSSwapShort(unsigned short value) {
    return CFSwapInt16(value);
}

static inline unsigned int NSSwapInt(unsigned int value) {
    return CFSwapInt32(value);
}

static inline unsigned long NSSwapLong(unsigned long value) {
    return sizeof(value) == sizeof(uint64_t) ? CFSwapInt64(value) : CFSwapInt32(value);
}

static inline unsigned long long NSSwapLongLong(unsigned long long value) {
    return CFSwapInt64(value);
}

static inline unsigned short NSSwapBigShortToHost(unsigned short value) {
    return CFSwapInt16BigToHost(value);
}

static inline unsigned int NSSwapBigIntToHost(unsigned int value) {
    return CFSwapInt32BigToHost(value);
}

static inline unsigned long NSSwapBigLongToHost(unsigned long value) {
    return sizeof(value) == sizeof(uint64_t) ? CFSwapInt64BigToHost(value) : CFSwapInt32BigToHost(value);
}

static inline unsigned long long NSSwapBigLongLongToHost(unsigned long long value) {
    return CFSwapInt64BigToHost(value);
}

static inline unsigned short NSSwapHostShortToBig(unsigned short value) {
    return CFSwapInt16HostToBig(value);
}

static inline unsigned int NSSwapHostIntToBig(unsigned int value) {
    return CFSwapInt32HostToBig(value);
}

static inline unsigned long NSSwapHostLongToBig(unsigned long value) {
    return sizeof(value) == sizeof(uint64_t) ? CFSwapInt64HostToBig(value) : CFSwapInt32HostToBig(value);
}

static inline unsigned long long NSSwapHostLongLongToBig(unsigned long long value) {
    return CFSwapInt64HostToBig(value);
}

static inline unsigned short NSSwapLittleShortToHost(unsigned short value) {
    return CFSwapInt16LittleToHost(value);
}

static inline unsigned int NSSwapLittleIntToHost(unsigned int value) {
    return CFSwapInt32LittleToHost(value);
}

static inline unsigned long NSSwapLittleLongToHost(unsigned long value) {
    return sizeof(value) == sizeof(uint64_t) ? CFSwapInt64LittleToHost(value) : CFSwapInt32LittleToHost(value);
}

static inline unsigned long long NSSwapLittleLongLongToHost(unsigned long long value) {
    return CFSwapInt64LittleToHost(value);
}

static inline unsigned short NSSwapHostShortToLittle(unsigned short value) {
    return CFSwapInt16HostToLittle(value);
}

static inline unsigned int NSSwapHostIntToLittle(unsigned int value) {
    return CFSwapInt32HostToLittle(value);
}

static inline unsigned long NSSwapHostLongToLittle(unsigned long value) {
    return sizeof(value) == sizeof(uint64_t) ? CFSwapInt64HostToLittle(value) : CFSwapInt32HostToLittle(value);
}

static inline unsigned long long NSSwapHostLongLongToLittle(unsigned long long value) {
    return CFSwapInt64HostToLittle(value);
}
