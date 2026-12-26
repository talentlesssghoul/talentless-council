"""Deterministic text fixtures. No network or model."""
import json
import re
import sys
from pathlib import Path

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


def template_parts():
    """The board is also a standalone demo. Replace its data when rendering a new run."""
    page = Path(__file__).with_name("board.html").read_text(encoding="utf-8")
    start = '<script id="data" type="application/json">'
    head, marker, tail = page.partition(start)
    example, end, footer = tail.partition("</script>")
    if not marker or not end:
        raise ValueError("Missing board data block")
    return head + marker, example, end + footer


def retry_trace():
    return json.loads(template_parts()[1])


def reply(name, data, scenario):
    ids = {i["text"]: i["id"] for i in data["ideas"]}
    if scenario == "retry":
        # The runner assigns fresh IDs after shuffling the proposals. Remap the
        # example by matching text so reviews still point to the same argument.
        demo = retry_trace()
        proposals = {p["author"]: p["text"] for p in demo["ideas"]}
        if data["stage"] == "ideas":
            return proposals[name]
        remap = {p["id"]: ids[p["text"]] for p in demo["ideas"]}
        if data["stage"] == "reviews":
            row = next(r for r in demo["reviews"] if r["author"] == name)
            return json.dumps(dict(text=row["text"], parents=[remap[p] for p in row["parents"]]))
        return re.sub(r"\bP[1-3]\b", lambda m: remap[m[0]], demo["result"])

    if data["stage"] == "ideas":
        return ideas[name]
    if data["stage"] == "reviews":
        a, b, text = reviews[name]
        return json.dumps(dict(text=text, parents=[ids[ideas[a]], ids[ideas[b]]]))
    return (f"Run five unassisted exports ({ids[ideas['Researcher']]}). "
            f"Use the offline report ({ids[ideas['Skeptic']]}) as the reader experience. "
            "It still leaves the operator with a terminal. If at least three operators fail during setup, "
            "prototype a launcher. Otherwise stop work on packaging and measure repeat use in a week.")


if __name__ == "__main__":
    payload = json.loads(sys.stdin.read().rsplit("\n", 1)[-1])
    print(reply(sys.argv[1], payload, sys.argv[2] if len(sys.argv) > 2 else "desktop"))
