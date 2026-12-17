# Task 4 · System security and defensive validation

Sumit Saini | ApexPlanet Cybersecurity & Ethical Hacking

[Report](Task4_Report.pdf) · [Offline console](Security_Console.html) · [Session transcript](session.txt) · [Replay frames](frames/) · [Test results](tests.log)

## Questions and findings

| Question | Evidence | Result |
| --- | --- | --- |
| Did the worker retain its intended function after network restriction? | [Child observations](evidence/dynamic.json) | Socket creation was denied and the label counter produced the expected two totals. |
| Can the lab detect and recover from a known edit? | [File comparison](evidence/integrity.json) | The altered digest differed. The restored bytes matched with file mode 600. |
| Did stopping one service affect another? | [Listener results](evidence/services.json) | The optional listener refused a fresh connection. The required one still returned OK. |
| Did an internal field leave the export? | [Field comparison](evidence/export.json) | Only event and outcome remained. |
| How sensitive is a rule to its window? | [Synthetic events](evidence/synthetic_events.csv) | Three of five cases flagged at 60 seconds, two at 55. |

## Components and reproducibility

The saved dashboard works offline. Download the HTML to use the simulator and awareness quiz. All event sequences are fictional. The quiz stores no credentials and makes no external requests.

The lab was run under Python 3.12 on Debian 13 with libseccomp.so.2 and permission to apply an additional seccomp filter in a child process. Its fixed tests require Linux and local loopback sockets. Node.js is used for the optional dashboard logic checks. No external Python packages are required.

- `python3 test_lab.py` runs the 16 automated checks with disposable working files. The suite includes ten event analysis tests and six control tests.
- `python3 lab.py` regenerates the fixed local experiments. The static review records the source digest. The dynamic stage refuses a mismatch.
- `python3 triage.py` regenerates the synthetic event data. The window includes events on both endpoints. Success clears recent failures after the priority check.
- `python3 dashboard.py` rebuilds Security_Console.html from the evidence files and template.
- `node check_console.js` validates tab, slider and quiz state using a small test harness.
- `sha256sum -c SHA256SUMS` checks the sample and seven evidence files against the recorded run. Regeneration overwrites the corresponding evidence files.

## Risk scenarios and mitigations

An unexpected program change warrants a comparison with an independently protected baseline. A mismatch is a signal to investigate before execution. A matching hash alone does not establish software safety. The included child is designed for the bundled trusted sample only. Resource limits and network restrictions do not provide full filesystem isolation. Do not substitute untrusted programs.

An unnecessary service increases exposure. The experiment demonstrates shutdown and continuity on two local listeners only. A production change would require dependency review, rollback planning and post-change monitoring. A filter in one child cannot establish the state of a host firewall.

A cluster of sign-in failures followed by success warrants review of device history and surrounding logs. A repeated failure alone does not prove compromise. The four fictional awareness cases reinforce independent verification and incident reporting.

## Walkthrough index

| Time | Topic |
| --- | --- |
| 00:00 | Environment and scope |
| 00:49 | Static sample review |
| 01:58 | Process limits and dynamic observations |
| 03:21 | File permissions and change detection |
| 04:17 | Listener shutdown and availability |
| 05:16 | Minimal audit export |
| 06:03 | Synthetic event analysis |
| 06:50 | Window boundary comparison |
| 07:29 | Awareness cases and console checks |
| 07:59 | Automated tests, checksums and repeated results |

The frames are from a timed terminal replay, named by elapsed seconds. The project does not document Metasploit exploitation, a reverse shell, credential attacks, host patching, persistent service changes or firewall configuration. No external system was targeted.
