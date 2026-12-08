#!/usr/bin/env python3
"""Upload a folder's files into an existing Zenodo draft, from the command line.

Create the draft in the browser first (metadata, "Reserve DOI", save); its ID is the number
in the draft's URL (zenodo.org/uploads/<ID>). This script only adds files: it never publishes
and never changes metadata, so check the draft and publish it in the browser.

Each file is uploaded with curl, then checked against the MD5 checksum Zenodo reports.
Files already in the draft with the same checksum are skipped, so rerunning resumes.
Files ending in .ok (packaging markers) are not uploaded.

Usage (on moray, in tmux; a token with the deposit:write scope, from Zenodo's
Applications -> Personal access tokens):
  read -s ZENODO_TOKEN && export ZENODO_TOKEN
  python3 zenodo_upload.py <draft-id> <folder>
  python3 zenodo_upload.py <draft-id> <folder> --dry-run      # list what would be uploaded
Environment: ZENODO_URL (default https://zenodo.org; https://sandbox.zenodo.org to practise)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

API = os.environ.get("ZENODO_URL", "https://zenodo.org").rstrip("/") + "/api"


def get(path, token):
    req = urllib.request.Request(f"{API}{path}", headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"GET {path}: HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(16 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def remote_files(dep_id, token):
    """filename -> md5 of the files already in the draft"""
    out = {}
    for f in get(f"/deposit/depositions/{dep_id}/files", token):
        out[f["filename"]] = f.get("checksum", "").removeprefix("md5:")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft_id")
    ap.add_argument("folder")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    token = os.environ.get("ZENODO_TOKEN") or sys.exit("set ZENODO_TOKEN (read -s ZENODO_TOKEN && export ZENODO_TOKEN)")

    dep = get(f"/deposit/depositions/{args.draft_id}", token)
    if dep.get("submitted"):
        sys.exit(f"draft {args.draft_id} is already published; make a new version in the browser first")
    bucket = dep["links"]["bucket"]
    title = dep.get("metadata", {}).get("title") or dep.get("title") or "(no title yet)"
    print(f"draft {args.draft_id}: {title}")

    files = sorted(f for f in os.listdir(args.folder)
                   if os.path.isfile(os.path.join(args.folder, f)) and not f.endswith(".ok"))
    if len(files) > 100:
        sys.exit(f"{len(files)} files: Zenodo allows at most 100 per record")
    total = sum(os.path.getsize(os.path.join(args.folder, f)) for f in files)
    print(f"{len(files)} files, {total / 1e9:.1f} GB in {args.folder}")

    have = remote_files(args.draft_id, token)
    failed = []
    for name in files:
        path = os.path.join(args.folder, name)
        size = os.path.getsize(path)
        print(f"\n== {name} ({size / 1e9:.2f} GB)", flush=True)
        local = md5(path)
        if have.get(name) == local:
            print("   already uploaded, checksum matches: skipped")
            continue
        if args.dry_run:
            print("   would upload" + (" (replacing a different version)" if name in have else ""))
            continue
        cmd = ["curl", "--fail-with-body", "--retry", "5", "--retry-all-errors", "--progress-bar",
               "-o", "/dev/null", "-H", f"Authorization: Bearer {token}",
               "-H", "Content-Type: application/octet-stream",
               "--upload-file", path, f"{bucket}/{name}"]
        if subprocess.run(cmd).returncode != 0:
            print(f"!! {name}: upload failed")
            failed.append(name)
            continue
        got = remote_files(args.draft_id, token).get(name)
        if got == local:
            print(f"   ok, checksum matches (md5 {local})")
        else:
            print(f"!! {name}: checksum mismatch (local {local}, Zenodo {got})")
            failed.append(name)

    print()
    if args.dry_run:
        print("dry run: nothing uploaded")
    elif failed:
        print(f"!! {len(failed)} file(s) failed: {', '.join(failed)}. Rerun the same command to retry them.")
        sys.exit(1)
    else:
        print(f"all {len(files)} files are in draft {args.draft_id}, checksums verified. "
              "Check the draft in the browser, then publish.")


if __name__ == "__main__":
    main()