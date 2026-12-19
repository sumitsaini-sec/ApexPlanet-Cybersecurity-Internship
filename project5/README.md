# Signal Desk · Awareness and incident response

**Sumit Saini** · ApexPlanet Cybersecurity & Ethical Hacking · Task 5

[Capstone report](Task5_Report.pdf) · [Post-incident review](Incident_Review.md) · [Portable exercise](Signal_Desk.html) · [Screenshots](frames/) · [Tests](tests.log)

![Recovery screen](frames/step4.png)

## Project selection

This is the security awareness phishing simulation option. The offline exercise connects individual triage decisions with a separate incident-response scenario. Eight fictional notices use reserved example domains. They contain no working links or credential forms. The project sends no email, makes no network requests and does not assess real users.

## Three views

1. **Training inbox.** Keep routine messages, verify ambiguous changes through a trusted channel and report suspicious notices. The practice score resets locally.
2. **Rule review.** Compare minimum signal counts against the same fixed report log. The exercise provides pre-labelled signals. It is not an automatic text classifier.
3. **Incident response.** Advance IR-005 through detection, containment, eradication, recovery and closure. The Python app applies each change to an in-memory SQLite database. The portable version replays saved snapshots.

The desktop screenshots show scripted demonstration choices. The test log and clock remain fixed, independent of training answers.

## Detection method

A message qualifies if at least one message from its domain was reported by the detection cutoff and the message itself meets the minimum signal count. Labels are used only to evaluate results. The table uses Report as the positive class.

| Minimum signals | Selected | True positives | False positives | Missed | Recall |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | M02, M04, M06, M07 | 3 | 1 | 0 | 100% |
| 2 | M02, M04, M06 | 3 | 0 | 0 | 100% |
| 3 | M02, M06 | 2 | 0 | 1 | 66.7% |
| 4 | None | 0 | 0 | 3 | 0% |

The default is two. This tiny designed set does not establish field performance. A domain without a timely report is a blind spot. A real deployment would need independent indicators, exception handling, policy review and a separate evaluation dataset.

![SQLite entities](ER_Diagram.png)

## Reproducibility

The portable HTML can be downloaded and opened locally with JavaScript enabled. No Python installation is needed for this version. The core engine uses Python 3 standard library modules. PyQt5 is optional for the desktop app. Node.js is used for a headless JavaScript logic check. Graphviz is needed only to regenerate the diagram from schema.dot.

| Entry point | Purpose |
| --- | --- |
| python3 engine.py run | Recreate the case and replace the exported evidence from the fixed inputs |
| python3 engine.py timeline | Show the simulated event clock |
| python3 engine.py metrics | Compare the four thresholds |
| python3 engine.py verify | Validate ordered action digests in the saved case |
| python3 inspect_case.py summary | Count folders at each checkpoint |
| python3 test_engine.py | Run 20 isolated tests |
| python3 desk.py | Launch the optional PyQt5 client |
| python3 build_portable.py | Rebuild the self-contained HTML from cases and evidence |
| node check_ui.js | Exercise the JavaScript state logic using a small DOM harness |
| sha256sum -c SHA256SUMS | Verify the input and evidence file fingerprints |

The saved evidence covers the fictional message set, the CSV exports and full JSON case. A standalone checksum file cannot prove authenticity against someone who can replace both files. Preserve an independent copy when evidence provenance matters.

## Presentation index

| Start | Material |
| --- | --- |
| 00:00 | Eight inbox decisions and explanations |
| 03:12 | Rule comparison |
| 04:00 | Recorded response states |
| 05:12 | Bash session replay, SQLite structure, test outputs and integrity checks |

The report includes the project plan and incident review. The 12-minute MP4 is packaged separately from this source folder for video sharing.
