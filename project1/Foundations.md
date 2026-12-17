# Foundations of cybersecurity

## What can go wrong with a lab note?

| Goal | Failure | Evidence or safeguard |
|---|---|---|
| Confidentiality | A second account reads a private note | Restrict directory traversal and file access. Protect data in transit with TLS. |
| Integrity | Someone changes the message | Compare recovered bytes against a trusted original. For hostile storage, use authenticated encryption. |
| Availability | The health service stops answering | Monitor response time, test recovery and keep backups. One HTTP success only proves one request worked. |

## Threats and responses

| Threat | Example signal | Defensive action |
|---|---|---|
| Phishing | A message requests urgent account verification on an unfamiliar domain | Confirm through a known channel and report the message. |
| Malware | Unexpected software starts at login | Isolate the device for investigation and review endpoint alerts. |
| Distributed denial of service | Many sources exhaust capacity and latency rises | Use upstream filtering and rate limits. |
| SQL injection | Database errors appear after unusual input | Separate parameters from SQL statements and limit database privileges. |
| Brute force | Repeated authentication failures | Correlate by time and account, apply throttling and multifactor authentication. |
| Ransomware | Large numbers of files change unexpectedly | Isolate affected hosts and test restoration from protected backups. |

Social engineering exploits trust, including by phone. Wireless attacks can involve a lookalike access point. Verify network identity and use protected connections. Insider risk includes accidental oversharing as well as deliberate misuse. Limit permissions and review access logs. An alert is a reason to investigate, not proof of compromise.

## From a host name to a response

A resolver checks cached records or asks a DNS server. A records map names to IPv4 addresses and AAAA records to IPv6. An alias can point to another name through a CNAME. Local host files may answer first. The demo uses a numeric address, so the localhost lookup is separate and proves no external DNS query.

HTTP carries a method, path, headers and sometimes a body. In this lab GET /health produced 200 OK with the body “lab ready”. With HTTPS, the client validates the certificate and establishes traffic keys before sending the HTTP request. Server logs still contain readable text because the server decrypts incoming data. TLS supersedes SSL.

| OSI layer | Main responsibility | TCP/IP model |
|---|---|---|
| 7 Application | HTTP messages and DNS queries | Application |
| 6 Presentation | Data encoding and representation | Application |
| 5 Session | Coordinating a dialogue | Application |
| 4 Transport | TCP delivers an ordered stream, UDP sends datagrams | Transport |
| 3 Network | IP addressing and routing | Internet |
| 2 Data link | Local frame delivery, such as Ethernet | Link |
| 1 Physical | Signals on cable or radio | Link |

The mapping is approximate. Loopback keeps traffic in the host network stack. No physical cable or wireless link is needed.

In an illustrative 192.168.56.0/24 network the first 24 bits describe the network. The mask is 255.255.255.0. The usual host range is .1 through .254, with .0 as network and .255 as broadcast. NAT translates addresses and sometimes ports across networks. A host-only adapter can connect guests and the host without an external uplink. Additional adapters or host forwarding can change that boundary. This subnet was never configured in the run.

## Encryption and trust

Symmetric encryption uses a shared secret. Asymmetric systems use a public and private key pair, for example to verify a digital signature. A certificate binds an identity to a public key. This lab trusts a temporary certificate explicitly and checks its IP address. It makes no public trust claim.

The file experiment uses AES-256-CBC and PBKDF2 with a random salt and 200,000 iterations. Base64 only represents bytes as text. CBC alone cannot authenticate a ciphertext. A production design needs authentication, such as an authenticated encryption scheme. SHA-256 produces a fixed-length fingerprint. An attacker able to replace both a file and its digest defeats a simple comparison. MD5 is included only for the historical comparison.

## Tool roles, studied only

- Wireshark displays packets, timestamps and protocol fields on a selected interface. This project contains endpoint logs only.
- Nmap inventories reachable network services within an authorized scope.
- Burp Suite can display requests and responses between a test browser and a web application.
- Netcat can exchange bytes over a socket for connectivity debugging.

Source for project scope and assessment criteria is the supplied ApexPlanet 60-day internship brief, pages 3–6.
