# IR-005 · Post-incident review

**Disposition** — Closed in a fictional exercise. No real account, mailbox or recipient was involved.

## Trigger and scope

M02 was reported at +01:00. M07 was reported at +01:15, but its only warning sign was urgency and the calendar independently confirmed the room change. The rule linked M02, M04 and M06 to notice.invalid. M04 had a simulated preview event. This is insufficient to infer a credential disclosure or compromise.

## Response log

| Offset | Action | Result |
| --- | --- | --- |
| +01:30 | Detect | Three linked records |
| +02:30 | Contain | Three copies quarantined and one local domain rule created |
| +04:00 | Eradicate | Copies removed from active mailboxes and audit records retained |
| +06:00 | Recover | Replay denied, trusted control permitted and five unrelated messages preserved |
| +08:00 | Close | Action chain and final state recorded |

All times are scripted. A failed recovery test rolled back the transaction when the simulated block was missing. The final exercise state does not imply a live mail-system change.

## Improvements

- SOC lead — evaluate a second independent signal source so an unreported domain can still reach a reviewer.
- Mail owner — review collateral impact before applying broad blocking and maintain a tested rollback path.
- Training lead — practise verifying urgent but plausible notices using separate channels.
- Detection engineer — assess unseen cases and track false alarms as well as misses.
- Audit owner — protect a copy of the final digest separately from the ledger.

[Event log](evidence/event.csv) · [Actions](evidence/action.csv) · [Metrics](evidence/metrics.csv) · [Full case](evidence/case.json)
