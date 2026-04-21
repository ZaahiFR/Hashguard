import hashlib
import os
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime


# Logging Setup
logging.basicConfig(
    filename="hashgurad.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Argument Parser 
def parse_args():
    parser = argparse.ArgumentParser(
        description="HashGuard - File Integrity Monitoring Tool"
    )
    parser.add_argument(
        "--baseline",
        action="store_true",
        help="Create a new baseline snapshot of the target directory"
    )
    parser.add_argument(
        "--monitor",
        action="store_true",
        help="Monitor the target directory against the existing baseline"
    )
    parser.add_argument(
        "--path",
        type=str,
        required=True,
        help="Path to the directory to monitor"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="baseline.json",
        help="Baseline JSON file path (default: baseline.json)"
    )
    return parser.parse_args()

# Hashing Function
def hash_file(filepath):
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()

    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(8192):
                md5.update(chunk)
                sha256.update(chunk)

        return {
            "md5": md5.hexdigest(),
            "sha256": sha256.hexdigest()
        }

    except (IOError, PermissionError) as e:
        logging.warning(f"Could not read file {filepath}: {e}")
        return None
    
    # Baseline Function
def create_baseline(directory, output_file):
    baseline = {}
    directory = Path(directory).resolve()

    if not directory.exists():
        print(f"[ERROR] Directory not found: {directory}")
        return

    print(f"\n[*] Creating baseline for: {directory}")
    print(f"[*] Scanning files...\n")

    for filepath in directory.rglob("*"):
        if filepath.is_file():
            relative_path = str(filepath.relative_to(directory))
            hashes = hash_file(filepath)

            if hashes:
                baseline[relative_path] = {
                    "md5": hashes["md5"],
                    "sha256": hashes["sha256"],
                    "size": filepath.stat().st_size,
                    "last_modified": datetime.fromtimestamp(
                        filepath.stat().st_mtime
                    ).strftime("%Y-%m-%d %H:%M:%S")
                }
                print(f"  [+] Hashed: {relative_path}")

    with open(output_file, "w") as f:
        json.dump(baseline, f, indent=4)

    print(f"\n[✓] Baseline created: {output_file}")
    print(f"[✓] Total files hashed: {len(baseline)}")
    logging.info(f"Baseline created for {directory} — {len(baseline)} files recorded.")

    # Monitor Function
def monitor_directory(directory, baseline_file):
    directory = Path(directory).resolve()

    if not directory.exists():
        print(f"[ERROR] Directory not found: {directory}")
        return

    if not Path(baseline_file).exists():
        print(f"[ERROR] Baseline file not found: {baseline_file}")
        print(f"[!] Run --baseline first to create a snapshot.")
        return

    with open(baseline_file, "r") as f:
        baseline = json.load(f)

    print(f"\n[*] Monitoring: {directory}")
    print(f"[*] Comparing against baseline: {baseline_file}\n")

    current_files = {}
    for filepath in directory.rglob("*"):
        if filepath.is_file():
            relative_path = str(filepath.relative_to(directory))
            hashes = hash_file(filepath)
            if hashes:
                current_files[relative_path] = hashes

    # Track results
    modified = []
    added = []
    deleted = []

    # Check for modified and added files
    for filepath, hashes in current_files.items():
        if filepath in baseline:
            if hashes["sha256"] != baseline[filepath]["sha256"]:
                modified.append(filepath)
                print(f"  [MODIFIED]  {filepath}")
                logging.warning(f"MODIFIED: {filepath}")
        else:
            added.append(filepath)
            print(f"  [ADDED]     {filepath}")
            logging.warning(f"ADDED: {filepath}")

    # Check for deleted files
    for filepath in baseline:
        if filepath not in current_files:
            deleted.append(filepath)
            print(f"  [DELETED]   {filepath}")
            logging.warning(f"DELETED: {filepath}")

    # Summary
    print(f"\n{'─'*50}")
    print(f"  Scan completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Modified : {len(modified)}")
    print(f"  Added    : {len(added)}")
    print(f"  Deleted  : {len(deleted)}")
    print(f"{'─'*50}")

    if not modified and not added and not deleted:
        print("\n  [✓] All files intact. No changes detected.")
        logging.info("Monitor scan complete — no changes detected.")
    else:
        total = len(modified) + len(added) + len(deleted)
        logging.info(f"Monitor scan complete — {total} change(s) detected.")


        # Main
def main():
    args = parse_args()

    if not args.baseline and not args.monitor:
        print("[ERROR] You must specify either --baseline or --monitor")
        return

    if args.baseline and args.monitor:
        print("[ERROR] Cannot use --baseline and --monitor at the same time")
        return

    if args.baseline:
        create_baseline(args.path, args.output)

    elif args.monitor:
        monitor_directory(args.path, args.output)

if __name__ == "__main__":
    main()