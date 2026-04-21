# HashGuard 🔒

A Python-based File Integrity Monitoring (FIM) tool developed as part of an 
MSc Ethical Hacking and Cybersecurity module at Abertay University.

## What it does
HashGuard monitors files and directories by computing SHA-256 and MD5 
cryptographic hashes, storing them as a baseline snapshot, and detecting 
any unauthorised changes — modifications, additions, and deletions.

## Usage

### Create a baseline
\```
python hashguard.py --baseline --path ./target_directory
\```

### Monitor for changes
\```
python hashguard.py --monitor --path ./target_directory
\```

## Detection Events
| Event | Description |
|---|---|
| MODIFIED | File exists but hash has changed |
| ADDED | New file not present in baseline |
| DELETED | File in baseline no longer exists |

## Requirements
Python 3.x — standard library only, no dependencies.

## Author
Zaahi Aydroos Fawzul Rahman — MSc Ethical Hacking and Cybersecurity, Abertay University