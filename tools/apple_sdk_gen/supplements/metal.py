"""ABI details omitted by the Metal DocC declarations."""

# The Apple metal-cpp declarations establish the overlaid vector fields, the
# four-column matrix, and the resource ID field. Metal Shading Language table
# 2.4 specifies the four-byte alignment of packed_float3, which section 6.18.6
# uses for the two vector records. Use the natural C alignment of uint64_t for
# MTLResourceID, also used by the repr(C) Rust binding.
# https://github.com/apple/metal-cpp/blob/c595afef4a5dc388f4047cd0c69f9e7f9468d9ed/Metal/MTLAccelerationStructureTypes.hpp#L40-L71
# https://github.com/apple/metal-cpp/blob/c595afef4a5dc388f4047cd0c69f9e7f9468d9ed/Metal/MTLTypes.hpp#L92-L95
# https://developer.apple.com/metal/Metal-Shading-Language-Specification.pdf
# https://github.com/gfx-rs/metal-rs/blob/cabf490d5fb2c53c0b2d7ecff7b2b869ba948cdb/src/types.rs#L86-L90
METAL_RECORDS = {
    "c:@S@_MTLPackedFloat3": """typedef struct _MTLPackedFloat3 {
    union {
        struct { float x, y, z; };
        float elements[3];
    };
} MTLPackedFloat3""",
    "c:@S@_MTLPackedFloat4x3": """typedef struct _MTLPackedFloat4x3 {
    MTLPackedFloat3 columns[4];
} MTLPackedFloat4x3""",
    "c:@S@MTLResourceID": """typedef struct MTLResourceID {
    uint64_t _impl;
} MTLResourceID""",
}

# Both Metal constants are NS::UIntegerMax, defined as UINTPTR_MAX.
# https://github.com/apple/metal-cpp/blob/c595afef4a5dc388f4047cd0c69f9e7f9468d9ed/Metal/MTLArgumentEncoder.hpp#L43
# https://github.com/apple/metal-cpp/blob/c595afef4a5dc388f4047cd0c69f9e7f9468d9ed/Metal/MTLVertexDescriptor.hpp#L100
# https://github.com/apple/metal-cpp/blob/c595afef4a5dc388f4047cd0c69f9e7f9468d9ed/Foundation/NSTypes.hpp#L37-L41
METAL_CONSTANT_INITIALIZERS = {
    "MTLAttributeStrideStatic": "UINTPTR_MAX",
    "MTLBufferLayoutStrideDynamic": "UINTPTR_MAX",
}
