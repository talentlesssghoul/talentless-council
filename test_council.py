import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import council


class TestCouncil(unittest.TestCase):
    def test_barrier_and_anonymity(self):
        def observe(argv, prompt, timeout):
            data = json.loads(prompt.splitlines()[-1])
            self.assertNotIn("author", prompt)
            self.assertNotIn("alice", prompt)
            if data["stage"] == "ideas":
                self.assertEqual(data["ideas"], [])
                return "idea"
            self.assertEqual(len(data["ideas"]), 2)
            if data["stage"] == "reviews":
                self.assertEqual(data["reviews"], [])
                return '{"parents":["P1","P8","P1"],"text":"review"}'
            self.assertEqual(len(data["reviews"]), 2)
            return "end"
        out = council.decide("question", {"alice":["a"], "bob":["b"]}, "bob", observe)
        self.assertEqual(out["result"], "end")
        self.assertEqual(out["reviews"][0]["parents"], ["P1"])

    def test_incomplete(self):
        def offline(argv, *_):
            if argv == ["a"]:
                raise FileNotFoundError
            return "one"
        out = council.decide("question", {"A":["a"], "B":["b"]}, "A", offline)
        self.assertFalse(out["result"])
        self.assertEqual(len(out["errors"]), 1)

    def test_report(self):
        self.assertNotIn("</script><img", council.report(dict(question="</script><img>")))

    def test_timeout(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            council.call([sys.executable, "-c", "import time;time.sleep(3)"], "x", .1)

    def test_demo(self):
        with tempfile.TemporaryDirectory() as temp:
            cmd = [sys.executable, str(Path(__file__).with_name("council.py").resolve())]
            subprocess.run(cmd, cwd=temp, check=True, capture_output=True)
            data = json.loads((Path(temp) / "run/trace.json").read_text())
            self.assertEqual(len(data["ideas"]), 3)
            self.assertEqual(len(data["reviews"]), 3)
            self.assertTrue(data["result"])
            self.assertEqual(data["errors"], [])
            self.assertNotEqual(subprocess.run(cmd, cwd=temp, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
