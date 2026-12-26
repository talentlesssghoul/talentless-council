# Three citations, two soups

A customer taps **Order** once. The kitchen printer produces ticket 042. Three seconds later the app still shows a spinner.

Should it send the order again?

In our deliberately flawed [example](board.html), three reviewers consider a retry. The chair takes a suggestion from every proposal. The app will wait three seconds, show a status message, retry once and ask the staff to check the queue if that fails. It even has a way to decide when to stop the trial.

The printer produces ticket 043.

## What the timeout tells us

The app knows it has no reply. Two different histories fit that observation.

| Where the connection failed | Tickets already printed | A retry with a new ID leaves |
| --- | ---: | ---: |
| Before the kitchen got the request | 0 | 1 ticket |
| After the kitchen printed it, before the reply arrived | 1 | 2 tickets |

A longer timeout might make this less frequent. It cannot tell these histories apart. Neither can a nicer spinner.

One reviewer asks what happens if the kitchen has already acted. Their objection changes the test. Instead of timing a response, count the tickets printed for one order.

## Repeat the failure

Save [board.html](board.html) with GitHub’s **Download raw file** button. Open the file locally and choose **Retry once**. Leave **Reuse order ID** unchecked for the first run. Then toggle it while looking at the receipt.

The demo fixes the initial condition. The first order arrived and its reply was lost. The kitchen is a set of IDs held in memory. Here is the whole experiment in Python.

```python
def printed_tickets(retry_id):
    kitchen = {"042"}  # Printed before the reply went missing.
    kitchen.add(retry_id)
    return len(kitchen)

assert printed_tickets("043") == 2
assert printed_tickets("042") == 1
```

A stable ID only helps when the receiving side remembers it. The demo assumes the kitchen can recognize an earlier order. It leaves out concurrent requests, restarts and a printer that fails between printing and saving a receipt. A real design needs to decide where that record lives, how long it lasts and what happens if the same ID comes back with different items.

## Read the review backwards

Start at the decision. The board finds all three proposal IDs in it. Open the review about the lost reply and trace its sources. You can now name the missing condition in a sentence.

> A retry after a lost acknowledgement must leave exactly one kitchen ticket for the original order.

That sentence gives the team a test. A fourth citation would only give it another link.

Run `python3 council.py --demo retry --out run-retry` for a shuffled version. The argument moves to a different position across runs. The test suite enumerates all six proposal orders and checks that the references still point to the arguments they mean.

This is a scripted counterexample, with no model calls or real orders. It shows why counting references alone cannot establish whether a decision dealt with dissent. It says nothing about how often a live model makes this mistake.

[Try Talentless Council](README.md#try-it-offline)
