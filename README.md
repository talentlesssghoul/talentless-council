# Talentless Council

**The council cites every proposal. The kitchen still makes two soups.**

Talentless Council asks text-based programs for independent proposals, lets them review one another without author labels, then asks a chair for a decision. Open a local HTML file to follow each argument back to its sources.

[Try the lost-reply demo](#try-it-offline) · [Why the order printed twice](lost-reply.md) · [Connect your own programs](#connect-your-own-programs)

[![A simulated retry prints two kitchen tickets. Selecting the second review highlights the two proposals it challenges.](retry.png)](lost-reply.md)

## Try it offline

**Just a browser.** Open [board.html](board.html) on GitHub, use **Download raw file** and open the saved HTML. The page is the entire demo. No server, model or account required.

1. Select **Retry once**. The first order reached the kitchen, but its acknowledgement went missing.
2. Turn on **Reuse order ID**. The simulated kitchen now recognizes the second request and returns the existing ticket.
3. Find the review that predicted this. Select **Trace** to highlight its sources. Reveal the authors when you have made up your mind.

**With Python 3.10+ on macOS or Linux**, run the same scripted example through the actual review protocol. Only the standard library is needed.

```sh
git clone https://github.com/talentlesssghoul/talentless-council.git
cd talentless-council
python3 council.py --demo retry --out run-retry
```

Open the printed file URL. Each run shuffles the IDs, so look for the argument instead of memorizing a card number. The question, proposals, reviews and decision are scripted. This is a reproducible example of a missed objection, with no claim about any particular model.

Running `python3 council.py` without flags generates a trace for a second question about building a desktop app for a command-line tool. [Preview that example](preview.png).

Each run writes `index.html` and `trace.json` to a fresh directory. Pick a new `--out` path to run again. Keep both files private if the question is sensitive. The author toggle hides names on screen. They remain in the files.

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

If the command reports a configuration error, correct the indicated JSON line or member settings and repeat the same command. Validation runs before reading stdin or creating the output directory. It does not check whether programs are installed.

Type the question and press Ctrl-D. With two members this can invoke five paid commands. Budget for **2 × member count + 1** invocations. There are no retries. A provider can charge for a timed-out call.

**Trust boundary.** A config can run arbitrary programs with your permissions and environment. A temporary directory is not a sandbox. Review local agent settings, disable tools and use isolated accounts. Questions and peer answers may leave your computer. Only use material all selected providers may receive. Output is not scrubbed for secrets.

## Protocol

1. Each of 2–6 programs gets the same question independently.
2. After the barrier, each receives shuffled proposals with IDs. Author labels are omitted. Text can still identify its writer. Reviewers can return `{"text":"...","parents":["P1","P2"]}`. Plain text is retained without edges.
3. The chair receives proposals and reviews with labels removed and is asked for one action, dissent and a stop rule. Fewer than two successful proposals stops the run. Missing reviews are flagged.

The decision carries its own counts, in the terminal, on the page and as `evidence` in `trace.json`.

| `evidence` | Reads as |
| --- | --- |
| `reviews_ok` 0 of `reviews_attempted` 4 | Every reviewer failed. The chair still answered, and the decision is marked **Unreviewed** |
| `reviews_ok` 4, `distinct_cited` 0 of `ideas` 4 | Four plain-text reviews with no links to follow |
| `reviews_ok` 4, `distinct_cited` 1 of `ideas` 4 | Four reviews of the same proposal. Counting links would say four |

A full count still cannot tell whether a review engaged with the proposal it cites. “Looks good. P1, P2, P3, P4” scores 4/4.

The trace records answers clipped at 6,000 characters each. The board links valid proposal and review IDs in the final text. Each ID counts once. These counts describe explicit mentions. Open the cited text to see whether a concern affected the decision.

For a fair comparison with one response, keep the budget and task fixed. Write down what would make the decision fail before you reveal the author names.

## Contribute

Run `python3 -m unittest -v`. Useful contributions include a counterexample to a decision, a failing test for a malformed response or a documented text-only adapter. Please use invented examples and share the expected result.

Built by [Talentless Studio](https://talentless.studio). MIT.
