# Task 2 · Network security and traffic review

Sumit Saini · ApexPlanet Cybersecurity & Ethical Hacking · Days 13–24

**Partial lab evidence.** A local application rejected a request for metrics and continued serving health checks. Eight tests passed. No live Nmap or OpenVAS scan took place. The absence of scanner data cannot establish that a system is safe.

[Report](Task2_Report.pdf) · [Terminal log](session.txt) · [Replay frames](frames/) · [Dashboard](Dashboard.html) · [Evidence](evidence/)

## What changed?

| Test | Baseline | Restricted | Meaning |
| --- | --- | --- | --- |
| GET /metrics | 200 | 403 | The request reached HTTP and the application denied it. |
| GET /health | Not measured | 200 | The allowed route still responded. |

The test does not measure network-layer enforcement. The service and client ran in one Debian network namespace using temporary loopback ports. FTP exchanged five readable control messages without authentication. The DNS responder returned a fixed local address for lab.test. The transaction ID and expected answer matched.

## Evidence

- The offline dashboard filters 13 records by protocol. Download and open the HTML locally to use the buttons. It makes no network requests.
- The PCAP file uses Upper PDU link type 252. It contains bytes received by local endpoints and application timestamps. There are no Ethernet, IP or TCP headers. Individual records are messages, not network packets.
- The JSON log and CSV preserve event details and access decisions. SHA256SUMS covers these three evidence files. Check the supplied run before regenerating it. A fresh run replaces these files, changes temporary values and requires a new manifest.
- The frames are taken from a timed replay of recorded Bash output. They are not Wireshark or scanner screenshots.
- Four synthetic windows test an illustrative rule for incomplete connections. Only the 320-start window with 22 completions triggered review. This is a logic check, not an observed attack.

## Code and verification

Python 3 and lxml are used. The project has no external target input. From this folder, python3 test_lab.py runs tests in temporary storage. python3 review.py summary validates saved records. Other views are http, ftp, dns and windows. The dashboard generator reads the saved evidence. The lab script generates a fresh run.

The optional offline XML reader accepts an existing Nmap XML inventory or Greenbone XML report using the inventory and severity views respectively. It reports aggregates only. The inventory counts explicit port state elements and omits grouped summaries. The severity view counts result records, including duplicates. Numeric bands are 9–10 critical, 7 to below 9 high, 4 to below 7 medium, above 0 to below 4 low, and 0 informational. Other values are unrated. Inputs are capped at 20 MB. No target-specific exports are included.

## Outstanding internship evidence

The requested scanner reports, reconnaissance evidence, Wireshark capture, network firewall test and scan demonstration remain outstanding. The accompanying walkthrough covers only the recorded experiment. Keep raw vulnerability reports and private network data out of public repositories.
