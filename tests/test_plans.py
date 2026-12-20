"""Exercise plan import without dialing a phone."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from callora import cli
from callora.plans import arguments


class PlanTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "test.json"
        self.plan = dict(target="My salon", goal="Ask for hours", context="", minutes=5, provider="gemini")

    def test_confirm(self):
        self.file.write_text(json.dumps(self.plan))
        with patch.object(cli, "call", return_value=0) as call:
            self.assertEqual(cli.main(["run", str(self.file)]), 0)
            args = call.call_args.args[0]
            self.assertFalse(args.yes)
            self.assertFalse(args.record)
            self.assertEqual(args.target, "My salon")
            self.assertEqual(args.max_minutes, 5)

    def test_invalid(self):
        for change in [dict(yes=True), dict(minutes=31), dict(minutes=True),
                       dict(goal=" "), dict(target="X\x1b"), dict(provider="other")]:
            self.file.write_text(json.dumps({**self.plan, **change}))
            with self.assertRaises(ValueError):
                arguments(self.file)


if __name__ == "__main__":
    unittest.main()
