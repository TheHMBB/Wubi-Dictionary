#!/usr/bin/env python3
"""Mirror the Rime Frost pinyin dictionary data files into this repo.

Only dictionary *data* is mirrored (cn_dicts/*.dict.yaml + essay.txt),
never schemas, Lua scripts or OpenCC data: Trime's preset dictionary
update must not pull executable/config content unattended. The mirrored
files are listed with SHA-256 hashes in manifest.json, which is signed
by scripts/sign_dict.py; Trime verifies the manifest signature, then
downloads only files whose hash differs from the local copy and checks
each download against the manifest hash before replacing anything.

Usage: build_pinyin_mirror.py --frost-dir rime-frost --version YYYYMMDD
Run from the repository root, after build_wubi_frost.py has regenerated
wubi86_frost.dict.yaml (it is included in the manifest too).
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
import time

# (upstream path, repo path, minimum entry lines)
PINYIN_FILES = [
    ("cn_dicts/8105.dict.yaml", "pinyin/cn_dicts/8105.dict.yaml", 5_000),
    ("cn_dicts/base.dict.yaml", "pinyin/cn_dicts/base.dict.yaml", 100_000),
    ("cn_dicts/ext.dict.yaml", "pinyin/cn_dicts/ext.dict.yaml", 50_000),
    ("cn_dicts/others.dict.yaml", "pinyin/cn_dicts/others.dict.yaml", 1_000),
    ("cn_dicts/corrections.dict.yaml", "pinyin/cn_dicts/corrections.dict.yaml", 50),
    ("essay.txt", "pinyin/essay.txt", 100_000),
]
WUBI_FILE = ("wubi86_frost.dict.yaml", "wubi86_frost.dict.yaml", 20_000)
MAX_FILE_BYTES = 20 * 1024 * 1024


def validate_dict(data: bytes, expected_name: str, min_entries: int, path: str) -> None:
    text = data.decode("utf-8")  # raises on invalid UTF-8
    lines = text.split("\n")
    header_end = next((i for i, ln in enumerate(lines) if ln.strip() == "..."), -1)
    # base.dict.yaml carries ~1900 lines of comments before its header.
    if header_end < 0 or header_end > 5000:
        raise ValueError(f"{path}: missing dictionary header")
    name = None
    for ln in lines[:header_end]:
        stripped = ln.strip()
        if stripped.startswith("name:"):
            name = stripped[len("name:"):].split(" #")[0].strip().strip("\"'")
            break
    if name != expected_name:
        raise ValueError(f"{path}: header name {name!r} != {expected_name!r}")
    entries = sum(
        1 for ln in lines[header_end + 1:]
        if ln.strip() and not ln.startswith("#") and "\t" in ln
    )
    if entries < min_entries:
        raise ValueError(f"{path}: only {entries} entries (< {min_entries})")


def validate_essay(data: bytes, min_entries: int, path: str) -> None:
    text = data.decode("utf-8")
    entries = 0
    for ln in text.split("\n"):
        if not ln.strip():
            continue
        parts = ln.rstrip("\r").split("\t")
        if len(parts) != 2 or not parts[0]:
            raise ValueError(f"{path}: malformed essay line {ln[:40]!r}")
        int(parts[1])  # weight must be an integer
        entries += 1
    if entries < min_entries:
        raise ValueError(f"{path}: only {entries} entries (< {min_entries})")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frost-dir", required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()

    upstream_commit = ""
    if os.path.exists(".upstream-commit"):
        upstream_commit = open(".upstream-commit", encoding="utf-8").read().strip()

    manifest_files = []
    # Wubi supplement first (already regenerated in repo root).
    for upstream_rel, repo_rel, min_entries in [WUBI_FILE] + PINYIN_FILES:
        src = repo_rel if upstream_rel == repo_rel else os.path.join(args.frost_dir, upstream_rel)
        if not os.path.exists(src):
            print(f"missing upstream file: {src}", file=sys.stderr)
            return 1
        data = open(src, "rb").read()
        if len(data) > MAX_FILE_BYTES:
            print(f"{upstream_rel}: {len(data)} bytes exceeds cap", file=sys.stderr)
            return 1
        try:
            if upstream_rel.endswith(".dict.yaml"):
                expected = os.path.basename(upstream_rel)[: -len(".dict.yaml")]
                validate_dict(data, expected, min_entries, upstream_rel)
            else:
                validate_essay(data, min_entries, upstream_rel)
        except (ValueError, UnicodeDecodeError) as e:
            print(f"validation failed: {e}", file=sys.stderr)
            return 1
        if src != repo_rel:
            os.makedirs(os.path.dirname(repo_rel), exist_ok=True)
            shutil.copyfile(src, repo_rel)
        manifest_files.append({
            "path": repo_rel,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        })
        print(f"mirrored {repo_rel} ({len(data)} bytes)")

    # Anti-rollback header: Trime rejects a manifest older than
    # the last one it accepted, or past its expiry, so a replayed
    # old signed manifest cannot downgrade dictionaries. When the
    # files are unchanged and the existing manifest is nowhere
    # near expiry, keep its header verbatim: re-issuing every run
    # would churn a commit (and a release) every three days for
    # no dictionary change. Renewal happens on file change, on
    # legacy manifests without the header, or within 30 days of
    # expiry.
    now = int(time.time())
    existing = {}
    if os.path.exists("manifest.json"):
        try:
            existing = json.load(open("manifest.json", encoding="utf-8"))
        except (ValueError, OSError):
            existing = {}
    same_files = existing.get("files") == manifest_files
    expires_at = existing.get("expires_at", 0)
    if same_files and expires_at > now + 30 * 24 * 3600:
        manifest = existing
        print("manifest unchanged; keeping existing issue/expiry")
    else:
        manifest = {
            "version": args.version,
            "issued_at": now,
            "expires_at": now + 90 * 24 * 3600,
            "key_id": "bai1",
            "upstream_commit": upstream_commit,
            "files": manifest_files,
        }
    with open("manifest.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("wrote manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
