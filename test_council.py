import json
import re
import subprocess
import sys
import tempfile
import unittest
from itertools import permutations
from pathlib import Path

import council
import fixture


class TestCouncil(unittest.TestCase):
    def test_config_errors_leave_output_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "models.json"
            out = Path(tmp) / "run"
            for content, hint in [(None, "Cannot read"), ('{"private":', "line 1"),
                                  ('[]', "members"), ('{"members":{},"chair":"a"}', "chair"),
                                  ('{"members":{"a":"bad","b":[]},"chair":"a"}', "array")]:
                if content is not None:
                    config.write_text(content, encoding="utf-8")
                run = subprocess.run([sys.executable, council.__file__, "--config", str(config),
                                      "--run", "--question", "test", "--out", str(out)],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 2)
                self.assertIn(hint, run.stderr)
                self.assertNotIn("Traceback", run.stderr)
                self.assertNotIn("private", run.stderr)
                self.assertFalse(out.exists())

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

    def test_decision_carries_its_evidence(self):
        cases = {
            "one proposal cited four times": ('{"text":"ok","parents":["P1","P1","P99"]}', 4, 1),
            "plain text": ("Looks good to me.", 4, 0),
            "every reviewer fails": (None, 0, 0),
        }
        for label, (review, received, cited) in cases.items():
            def answer(argv, prompt, timeout, review=review):
                stage = json.loads(prompt.splitlines()[-1])["stage"]
                if stage == "reviews" and review is None:
                    raise ValueError("no answer")
                return review if stage == "reviews" else "text"
            with self.subTest(label):
                out = council.decide("question", {n: [n] for n in "abcd"}, "a", answer)
                self.assertTrue(out["result"])
                self.assertEqual(out["evidence"], dict(
                    reviews_ok=received, reviews_attempted=4, distinct_cited=cited, ideas=4))

    def test_no_review_is_attempted_after_a_stopped_run(self):
        def answer(argv, *_):
            if argv != ["a"]:
                raise ValueError("no answer")
            return "text"
        out = council.decide("question", {n: [n] for n in "abc"}, "a", answer)
        self.assertEqual(out["evidence"], dict(reviews_ok=0, reviews_attempted=0, distinct_cited=0, ideas=1))

    def test_terminal_names_an_unreviewed_decision(self):
        program = ("import json,sys\n"
                   "stage = json.loads(sys.stdin.read().splitlines()[-1])['stage']\n"
                   "sys.exit(1) if stage == 'reviews' and sys.argv[1] == 'down' else print('text')")
        for state, line in [("up", "Decision: reviews 2/2, proposals they cite 0/2"),
                            ("down", "Unreviewed decision: reviews 0/2, proposals they cite 0/2")]:
            with self.subTest(state), tempfile.TemporaryDirectory() as temp:
                config = Path(temp, "models.json")
                member = [sys.executable, "-c", program, state]
                config.write_text(json.dumps(dict(members=dict(a=member, b=member), chair="a")), encoding="utf-8")
                run = subprocess.run([sys.executable, council.__file__, "--config", str(config), "--question", "test",
                                      "--run", "--out", str(Path(temp, "run"))], capture_output=True, text=True, check=False)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn(line, run.stderr.splitlines())
                self.assertEqual(len(run.stdout.splitlines()), 1)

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
            self.assertNotEqual(subprocess.run(cmd, cwd=temp, capture_output=True, check=False).returncode, 0)


    def test_retry_exposes_dropped_objection(self):
        with tempfile.TemporaryDirectory() as temp:
            cmd = [sys.executable, str(Path(__file__).with_name("council.py").resolve()), "--demo", "retry"]
            run = subprocess.run(cmd, cwd=temp, capture_output=True, text=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            folder = Path(temp, "run")
            data = json.loads((folder / "trace.json").read_text(encoding="utf-8"))
            self.assertEqual(data["demo"], "retry")
            self.assertEqual(data["errors"], [])
            self.assertEqual(len(data["ideas"]), 3)
            self.assertEqual(len(data["reviews"]), 3)
            proposals = {p["author"]: p["id"] for p in data["ideas"]}
            self.assertEqual(set(proposals), {"Product", "Support", "Kitchen"})
            [objection] = [r for r in data["reviews"] if "order ID" in r["text"]]
            self.assertEqual(set(objection["parents"]), {proposals["Product"], proposals["Support"]})
            self.assertTrue(all(p in data["result"] for p in proposals.values()))
            self.assertNotIn("order ID", data["result"])
            self.assertEqual((folder / "index.html").read_text(encoding="utf-8"), council.report(data))

    def test_retry_ids_follow_the_argument_in_every_order(self):
        trace = fixture.retry_trace()
        for order in permutations(trace["ideas"]):
            ideas = [{"id": f"P{n}", "text": item["text"]} for n, item in enumerate(order, 1)]
            ids = {item["author"]: proposal["id"] for item, proposal in zip(order, ideas)}
            data = {"stage": "reviews", "ideas": ideas}
            answer = json.loads(fixture.reply("Kitchen", data, "retry"))
            self.assertEqual(answer["parents"], [ids["Product"], ids["Support"]])
            data["stage"] = "result"
            result = fixture.reply("Product", data, "retry")
            self.assertEqual(re.findall(r"\bP\d+\b", result), [ids[n] for n in ("Product", "Support", "Kitchen")])

    def test_retry_cannot_start_live_programs(self):
        with tempfile.TemporaryDirectory() as temp:
            cmd = [sys.executable, str(Path(__file__).with_name("council.py").resolve()), "--demo", "retry",
                   "--question", "test", "--config", "never-read.json", "--run"]
            run = subprocess.run(cmd, cwd=temp, capture_output=True, text=True, check=False)
            self.assertEqual(run.returncode, 2)
            self.assertIn("--demo", run.stderr)
            self.assertFalse(Path(temp, "run").exists())

    def test_custom_report_does_not_include_fixture_answers(self):
        data = dict(question="A < B? </script>", ideas=[], reviews=[], errors=[], chair="a", result="no")
        page = council.report(data)
        self.assertNotIn(fixture.retry_trace()["question"], page)
        self.assertNotIn(fixture.retry_trace()["result"], page)
        self.assertNotIn("A < B", page)
        self.assertIn("A \\u003c B", page)


if __name__ == "__main__":
    unittest.main()
