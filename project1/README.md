# Project 1 · Foundation & Environment Setup

This lab tests who can read a file, how a client verifies a local HTTPS endpoint and whether an encrypted message can be recovered byte for byte.

## Results

| Experiment | Observation | Evidence |
| --- | --- | --- |
| Linux permissions | Directory mode 700 and file mode 600 | [Owner access](evidence/screenshots/03.png) |
| Local networking | The HTTP and HTTPS services each returned 200 OK | [HTTP](evidence/screenshots/05.png) · [TLS 1.3](evidence/screenshots/07.png) |
| Hashing | Changing one letter changed both MD5 and SHA-256 | [Digest comparison](evidence/screenshots/08.png) |
| OpenSSL | The recovered 37-byte note matched the original | [Encryption](evidence/screenshots/09.png) · [Comparison](evidence/screenshots/10.png) |

[Lab report](Internship_Report.pdf) · [Full transcript](evidence/session.txt) · [Foundation notes](Foundations.md) · [Linux cheat sheet](Linux_Cheat_Sheet.md)

## Reproduce the checks

The scripts use Python 3, pexpect, Bash, OpenSSL 3 and Debian command-line utilities. With these dependencies available, run the following from this directory.

```sh
python3 test_lab.py
```

The test launches [lab.py](lab.py) in a temporary directory. [exchange.py](exchange.py) handles a single request on IPv4 loopback for each protocol. Temporary credentials are removed at the end. Ports, certificate dates and ciphertext vary between runs. The CBC example demonstrates file recovery only.

## Scope

The evidence comes from a hosted Debian workspace. The report describes the original recording. The later music-only video replays a separate run, so its temporary values may differ. The internship's Kali and target VM screenshots, host-only configuration and Wireshark capture are still outstanding. The network tool notes describe concepts only.
