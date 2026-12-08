#!/usr/bin/env python3
"""Upload a folder's files into an existing Zenodo draft, from the command line.

Create the draft in the browser first (metadata, "Reserve DOI", save); its ID is the number
in the draft's URL (zenodo.org/uploads/<ID>). This script only adds files: it never publishes
and never changes metadata, so check the draft and publish it in the browser.

Uses Zenodo's draft files API (/api/records/<ID>/draft/files): each file is registered,
its content uploaded with curl, committed, then checked against the MD5 checksum Zenodo
reports. Files already in the draft with the same checksum are skipped, so rerunning resumes;
a file that is there but incomplete or different is replaced. Files ending in .ok (packaging
markers) are not uploaded.

Usage (on moray, in tmux; a token with the deposit:write scope, from Zenodo's
Applications -> Personal access tokens):
  export ZENODO_TOKEN=$(cat ~/.zenodo_token)
  python3 zenodo_upload.py <draft-id> <folder> --dry-run      # list what would be uploaded
  python3 zenodo_upload.py <draft-id> <folder>
Environment: ZENODO_URL (default https://zenodo.org; https://sandbox.zenodo.org to practise)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get("ZENODO_URL", "https://zenodo.org").rstrip("/") + "/api"


def call(method, path, token, body=None, ok_missing=False):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{API}{path}", data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        if ok_missing and e.code == 404:
            return None
        sys.exit(f"{method} {path}: HTTP {e.code}: {e.read().decode(errors='replace')[:800]}")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(16 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def draft_files(rid, token):
    """key -> (md5, status) of the files already in the draft"""
    out = {}
    for f in call("GET", f"/records/{rid}/draft/files", token).get("entries", []):
        out[f["key"]] = ((f.get("checksum") or "").removeprefix("md5:"), f.get("status"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft_id")
    ap.add_argument("folder")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    token = os.environ.get("ZENODO_TOKEN") or sys.exit("set ZENODO_TOKEN (export ZENODO_TOKEN=$(cat ~/.zenodo_token))")
    rid = args.draft_id

    draft = call("GET", f"/records/{rid}/draft", token)
    title = draft.get("metadata", {}).get("title", "(no title yet)")
    print(f"draft {rid}: {title}")
    if isinstance(draft.get("files"), dict) and draft["files"].get("enabled") is False:
        sys.exit("this draft is set to metadata-only (no files): untick that in the browser, save, and rerun")

    files = sorted(f for f in os.listdir(args.folder)
                   if os.path.isfile(os.path.join(args.folder, f)) and not f.endswith(".ok"))
    if len(files) > 100:
        sys.exit(f"{len(files)} files: Zenodo allows at most 100 per record")
    total = sum(os.path.getsize(os.path.join(args.folder, f)) for f in files)
    print(f"{len(files)} files, {total / 1e9:.1f} GB in {args.folder}")

    have = draft_files(rid, token)
    failed = []
    for name in files:
        path = os.path.join(args.folder, name)
        print(f"\n== {name} ({os.path.getsize(path) / 1e9:.2f} GB)", flush=True)
        local = md5(path)
        if have.get(name) == (local, "completed"):
            print("   already uploaded, checksum matches: skipped")
            continue
        if args.dry_run:
            print("   would upload" + (" (replacing an incomplete or different copy)" if name in have else ""))
            continue
        key = urllib.parse.quote(name, safe="")
        if name in have:
            call("DELETE", f"/records/{rid}/draft/files/{key}", token, ok_missing=True)
        call("POST", f"/records/{rid}/draft/files", token, body=[{"key": name}])
        with tempfile.NamedTemporaryFile() as resp:
            cmd = ["curl", "--fail-with-body", "--retry", "3", "--progress-bar", "-A", "zenodo-upload-script/1.0",
                   "-X", "PUT", "-o", resp.name,
                   "-H", f"Authorization: Bearer {token}", "-H", "Content-Type: application/octet-stream",
                   "--upload-file", path, f"{API}/records/{rid}/draft/files/{key}/content"]
            if subprocess.run(cmd).returncode != 0:
                print(f"!! {name}: upload failed; Zenodo said: {open(resp.name).read()[:800]}")
                failed.append(name)
                continue
        call("POST", f"/records/{rid}/draft/files/{key}/commit", token)
        got = draft_files(rid, token).get(name)
        if got == (local, "completed"):
            print(f"   ok, checksum matches (md5 {local})")
        else:
            print(f"!! {name}: after upload Zenodo reports {got}, local md5 {local}")
            failed.append(name)

    print()
    if args.dry_run:
        print("dry run: nothing uploaded")
    elif failed:
        print(f"!! {len(failed)} file(s) failed: {', '.join(failed)}. Rerun the same command to retry them.")
        sys.exit(1)
    else:
        print(f"all {len(files)} files are in draft {rid}, checksums verified. "
              "Check the draft in the browser, then publish.")


if __name__ == "__main__":
    main()