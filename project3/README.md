# Task 3 · Web application security

Sumit Saini | ApexPlanet Cybersecurity & Ethical Hacking

[Testing report](Task3_Report.pdf) · [Results](evidence/results.csv) · [Terminal transcript](session.txt) · [Replay frames](frames/) · [Offline dashboard](Security_Dashboard.html)

## What was measured

Two independent HTTP clients tested a Python notebook on IPv4 loopback. Each run starts a fresh in-memory SQLite database. All 36 checks passed twice. A pass means the observed behavior matched the particular test. For denial tests, a 4xx response can be the correct result.

| Scenario | Control | Verification |
| --- | --- | --- |
| A title contains punctuation | Bind owner and title as SQL parameters | One exact result and no cross-session match |
| A title resembles formatting | Escape both the reflected query and stored note in HTML text | HTML parser saw text without an extra element |
| A form uses a stale token | Bind tokens to sessions, rotate after writes and check supplied origins | Valid write succeeded once and rejected changes did not persist |
| A guide name resembles a location | Resolve only fixed article names | Unknown and ambiguous choices returned 404 |
| A request is malformed | Validate fields, host, media type and body length | Four cases returned the expected rejection |
| A response is missing policy headers | Apply headers to normal and application error responses | Seven checks and a separate 404 check |

## Implementation

Only Python 3 standard library modules are required. The recorded environment used Debian 13 with Python 3.12. The standalone app entry point is `python3 app.py`. It prints a temporary loopback URL and ends on Enter. The notebook stores no real credentials. Use only disposable data. Each successful save rotates the form token, so return to the notebook for a fresh form.

The independent test entry point is `python3 audit.py`. It starts and closes its own local service, replaces the three evidence files and exits nonzero if a check fails. `python3 compare.py` compares an offline fixture with selected observed header values. `python3 dashboard.py` rebuilds the standalone HTML from the saved JSON. Open the downloaded HTML locally for group filters, search and pass/fail selection.

The recorded SHA256SUMS covers the evidence files. The transcript contains no cookie or token values. The two log files show the initial run and repeat run. Replay frames are named by elapsed seconds.

## Walkthrough

| Time | Topic |
| --- | --- |
| 00:00 | Local runtime, database and scope |
| 00:51 | Start the regression suite |
| 01:25 | Session cookies and isolation |
| 01:53 | Parameter binding and exact lookup |
| 02:34 | Stored and reflected text encoding |
| 03:28 | CSRF decisions and final state |
| 04:22 | Fixed help content |
| 04:58 | Request validation |
| 05:28 | Header comparison and response evidence |
| 06:19 | Dashboard and evidence checksums |
| 07:06 | Reproducibility and closing results |

## Boundaries

This teaching app uses local HTTP and an in-memory store. It is unsuitable for public hosting. There is no authentication system, production TLS configuration or session expiry. The headers are application responses, not an Apache configuration or external rating. Test inputs were benign. DVWA exploitation, credential extraction, password attacks, file execution, Burp Suite and external scanning are outside the recorded work.
