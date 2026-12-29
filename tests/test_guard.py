import json, os, pathlib, shutil, subprocess, sys, tempfile, unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "guard.py"


def run(payload, env=None):
    return subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(payload), text=True,
                          capture_output=True, env={**os.environ, **(env or {})})


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def call(self, event, tool="Bash", cmd="npm test"):
        return run({"hook_event_name": event, "tool_name": tool, "session_id": "s", "cwd": "/x",
                    "tool_input": {"command": cmd}}, env={"CLAUDE_PLUGIN_DATA": self.tmp})

    def test_blocks_after_two_failures(self):
        self.call("PostToolUseFailure"); self.assertEqual(self.call("PreToolUse").stdout, "")
        self.call("PostToolUseFailure"); self.assertIn('"deny"', self.call("PreToolUse").stdout)
        self.assertEqual(self.call("PreToolUse", cmd="ls").stdout, "")

    def test_edit_resets(self):
        self.call("PostToolUseFailure"); self.call("PostToolUseFailure")
        self.call("PostToolUse", tool="Edit")
        self.assertEqual(self.call("PreToolUse").stdout, "")


if __name__ == "__main__":
    unittest.main()
