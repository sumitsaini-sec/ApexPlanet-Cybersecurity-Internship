# Linux quick reference

Examples refer to the disposable workspace. The transcript records the exact commands that ran.

| Command | Meaning |
|---|---|
| pwd | Show the working directory. |
| mkdir private | Create a directory. |
| cd private or cd .. | Enter the directory or return to its parent. |
| ls -ld . note.txt | List metadata for the directory itself and the file. |
| chmod 700 . | Allow the owner to list, modify and traverse the directory. |
| chmod 600 note.txt | Give only the owner read and write permission. |
| chown "$(id -u):$(id -g)" note.txt | Reapply the current user and primary group on this owned file. |
| stat -c "%a %n" note.txt | Display the numeric mode and filename. |
| apt --version | Identify the package management client. |
| dpkg-query -W openssl | Ask the local database for a package record. |
| command -v openssl | Check how the shell resolves an executable. |
| getent hosts localhost | Consult the system name service for the local host. |
| sha256sum recovered | Calculate the digest of a file. |
| cmp private/note.txt recovered | Return status zero for identical bytes. |

Each permission digit adds 4 for read, 2 for write and 1 for execute or directory traversal. The three digits represent owner, group and others.

## Reference only

| Utility | Purpose |
|---|---|
| ifconfig | View interface addresses and link flags. |
| ping | Check ICMP echo replies. No response can also mean filtering. |
| netstat | Display sockets, routes and connection state. |
| traceroute | Estimate hops using increasing packet lifetimes. |
| apt update | Refresh package metadata. |
| apt install | Request installation of a selected package and dependencies. |

No system packages were changed. The four listed legacy network commands were unavailable in the workspace.
