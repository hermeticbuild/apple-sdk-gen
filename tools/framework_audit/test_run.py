import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from .run import client_commands


class ClientStageTests(unittest.TestCase):
    def test_client_retries_a_conventional_header_in_a_different_language(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            directory = root / "routes/CoreAudioTypes"
            directory.mkdir(parents=True)
            target = "arm64-apple-macos15.0"
            (directory / "routes.json").write_text(json.dumps({"framework": "CoreAudioTypes", "target": target,
                "language": "objective-c", "results": [{"kind": "header", "route": "CoreAudioTypes/CoreAudioTypes.h",
                                                        "outcomes": {"reference": "fail"}}]}))
            args = SimpleNamespace(client_language=None, generated_sdk=root / "generated", target=target)
            (command,) = client_commands(args, ["CoreAudioTypes"], root / "routes", root / "checks", ())
            self.assertEqual(command[command.index("--language") + 1], "c")
            self.assertEqual(command[command.index("--header") + 1], "CoreAudioTypes/CoreAudioTypes.h")

            args.client_language = "objective-c"
            self.assertEqual(client_commands(args, ["CoreAudioTypes"], root / "routes", root / "checks", ()), [])
