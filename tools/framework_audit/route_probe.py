"""Run one route probe. This code also ships with the replay entry point."""

from functools import lru_cache
from pathlib import Path
import re
import subprocess

MODULE_CACHE = "@MODULE_CACHE@"
SOURCE_ERROR = re.compile(r"^.+?:\d+:\d+: (?:fatal )?error: .*", re.MULTILINE)
ERROR = re.compile(r"^.*\berror:", re.MULTILINE)
MODULE_IMPORT = re.compile(r"^<stdin>:\d+:\d+: remark: importing module '([^']+)' from '(.*)' \[-Rmodule-import\]$",
                           re.MULTILINE)
MODULE_MAP_FILE = re.compile(r"^\s*Module map file: (.+)$", re.MULTILINE)


@lru_cache(maxsize=None)
def pcm_owner(clang, pcm):
    result = subprocess.run([clang, "--no-default-config", "-module-file-info", pcm],
                            capture_output=True, text=True, errors="replace", env={"LC_ALL": "C"})
    match = MODULE_MAP_FILE.search(result.stdout) if result.returncode == 0 else None
    return Path(match[1]) if match else None


def observe(command, source, kind, spelling, expected, cache, env):
    try:
        result = subprocess.run([arg.replace(MODULE_CACHE, str(cache)) for arg in command],
                                input=source, capture_output=True, text=True, errors="replace", env=env)
    except OSError as exc:
        return "unmeasured", str(exc)
    if result.returncode:
        source_errors = SOURCE_ERROR.findall(result.stderr)
        failed = result.returncode == 1 and source_errors and len(source_errors) == len(ERROR.findall(result.stderr))
        return "fail" if failed else "unmeasured", result.stderr
    if kind == "header":
        direct = [Path(line[2:].rstrip()) for line in result.stderr.splitlines() if line.startswith(". ")]
        if not direct:
            return "unmeasured", f"Clang did not report an included header for {spelling}"
        if not any(path.resolve() == expected.resolve() for path in direct):
            return "fail", f"{spelling} resolved outside the selected bundle; expected {expected}"
    else:
        top = spelling.partition(".")[0]
        pcms = {pcm for name, pcm in MODULE_IMPORT.findall(result.stderr) if name == top}
        if len(pcms) != 1:
            return "unmeasured", f"Clang did not report a unique loaded PCM for {top}"
        try:
            owner = pcm_owner(command[0], pcms.pop())
        except OSError as exc:
            return "unmeasured", str(exc)
        if owner is None:
            return "unmeasured", f"Clang did not report a module map for {top}"
        if owner.resolve() != expected.resolve():
            return "fail", f"{spelling} loaded {owner}; expected {expected}"
    return "pass", ""
