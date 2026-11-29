"""Emit the audio records whose public field types the composed SDK provides."""

import asyncio
import sys
from pathlib import Path

from tools.apple_sdk_gen.crawler.cache import CacheDB
from tools.apple_sdk_gen.crawler.client import APIClient
from tools.apple_sdk_gen.crawler.symbol import parse_symbol
from tools.apple_sdk_gen.generators.objc_header import render_struct_definition
from tools.apple_sdk_gen.models.types import PlatformName


RECORDS = (
    "AudioBuffer", "AudioBufferList", "AudioClassDescription",
    "AudioStreamPacketDependencyDescription", "AudioStreamPacketDescription",
    "AudioValueRange", "AudioValueTranslation",
)


async def read_declaration(client, path):
    symbol = await parse_symbol(client, path, "CoreAudioTypes")
    symbol = symbol.for_platform(PlatformName.MACOS).for_objc() if symbol else None
    if not symbol or not symbol.objc_declaration:
        raise ValueError(f"Missing macOS C declaration at {path}")
    return symbol


async def emit(cache_dir):
    if not (cache_dir / "cache.db").is_file():
        raise ValueError(f"Missing pinned DocC cache at {cache_dir}")
    cache = CacheDB(cache_dir, ttl=None)
    try:
        async with APIClient(cache=cache, cache_only=True) as client:
            for name in RECORDS:
                record = await read_declaration(client, f"/documentation/coreaudiotypes/{name.lower()}")
                fields = [await read_declaration(client, path) for path in record.children]
                declaration = render_struct_definition(record, fields)
                if not declaration or not declaration.startswith(f"typedef struct {name} {{"):
                    raise ValueError(f"Cannot establish the fields and their order for {name}")
                print(f"\n{declaration}")
    finally:
        cache.close()


if __name__ == "__main__":
    asyncio.run(emit(Path(sys.argv[1])))
