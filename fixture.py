"""Deterministic text fixtures. No network or model."""
import json
import sys

ideas = {
    "Builder": "Prototype a native app. One-click exports might help people who avoid terminals.",
    "Researcher": "Give five first-time users the CLI and watch where they stop. Record time to first export.",
    "Skeptic": "Test an install-free HTML report before maintaining installers on three platforms."
}
reviews = {
    "Builder": ("Researcher", "Skeptic", "Compare CLI setup with opening a local report. Count successful exports."),
    "Researcher": ("Builder", "Skeptic", "A report helps readers but cannot fix installation for the person running the tool."),
    "Skeptic": ("Builder", "Researcher", "Ask users to repeat the export a week later. A guided first run can hide friction.")
}
if __name__ == "__main__":
    name = sys.argv[1]
    data = json.loads(sys.stdin.read().splitlines()[-1])
    ids = {i["text"]: i["id"] for i in data["ideas"]}
    if data["stage"] == "ideas":
        print(ideas[name])
    elif data["stage"] == "reviews":
        a, b, text = reviews[name]
        print(json.dumps(dict(text=text, parents=[ids[ideas[a]], ids[ideas[b]]])))
    else:
        print(f"Run five unassisted exports ({ids[ideas['Researcher']]}). "
              f"Use the offline report ({ids[ideas['Skeptic']]}) as the reader experience. "
              "It still leaves the operator with a terminal. If at least three operators fail during setup, "
              "prototype a launcher. Otherwise stop work on packaging and measure repeat use in a week.")
