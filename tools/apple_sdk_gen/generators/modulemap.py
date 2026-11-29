from __future__ import annotations


def generate_modulemap(
    framework_name: str, textual_headers: tuple[str, ...] = (), *, umbrella_header: str | None = None,
) -> str:
    umbrella = umbrella_header or f"{framework_name}.h"
    textual = "".join(f'  textual header "{header}"\n' for header in textual_headers)
    return (
        f'framework module {framework_name} [system] {{\n'
        f'  umbrella header "{umbrella}"\n'
        f'{textual}'
        f'  export *\n'
        f'  module * {{ export * }}\n'
        f'}}\n'
    )
