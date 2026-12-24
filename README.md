# Talentless Council

**What changed between the first idea and the final decision?** Run a blind review across your own model CLIs and open a local, clickable decision trace.

![A three-way review with links back to the initial proposals](preview.png)

## Try it offline

Python 3.10+ on macOS or Linux. Standard library only.

```sh
git clone https://github.com/talentlesssghoul/talentless-council.git
cd talentless-council
python3 council.py
```

Open the printed file URL. The included example asks whether a CLI needs a desktop app. Three scripted fixtures disagree about installation and repeat use. Follow a review back to its parents, then reveal the authors. No accounts, model calls, network requests or server required for the demo.

Each run writes a new directory with `index.html` and `trace.json`. Use `--out run2` to run again. Keep both files private if the question is sensitive.

## Connect your own programs

A member is an executable that reads one UTF-8 prompt from stdin and prints the final answer to stdout. The working directory is temporary. Use absolute paths to scripts. For example, if your installed CLIs support these flags, save this as `models.local.json` and review the commands first.

```json
{
  "members": {
    "writer": ["claude", "-p", "--tools", "", "--no-session-persistence"],
    "reviewer": ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only", "-"]
  },
  "chair": "reviewer"
}
```

```sh
python3 council.py --config models.local.json --run --out run-live --question -
```

Type the question and press Ctrl-D. With two members this can invoke five paid commands. Budget for **2 × member count + 1** invocations. There are no retries. A provider can charge for a timed-out call.

**Trust boundary.** A config can run arbitrary programs with your permissions and environment. A temporary directory is not a sandbox. Review local agent settings, disable tools and use isolated accounts. Questions and peer answers may leave your computer. Only use material all selected providers may receive. Output is not scrubbed for secrets.

## Protocol

1. Each of 2–6 programs gets the same question independently.
2. After the barrier, each receives shuffled proposals with IDs. Author labels are omitted. Text can still identify its writer. Reviewers can return `{"text":"...","parents":["P1","P2"]}`. Plain text is retained without edges.
3. The chair receives proposals and reviews with labels removed and is asked for one action, dissent and a stop rule. Fewer than two successful proposals stops the run. Missing reviews are flagged.

The trace records published answers only, clipped at 6,000 characters each. Edges are model-supplied references, not proof of influence. This is an experimental protocol. Compare with a single response at a similar budget before drawing conclusions.

## Contribute

Run `python3 -m unittest -v`. Useful contributions include a small offline fixture where the chair loses a minority view, a failing test for a malformed response, or a documented text-only adapter. Please use invented examples and share the expected result.

Built by [Talentless Studio](https://talentless.studio). MIT.
