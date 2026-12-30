"""Validate case-record documents against schema/case.schema.json.

Usage:
    python tools/validate_cases.py                     # validate cases/*.json
    python tools/validate_cases.py --source-repo PATH  # also re-derive each
                                                       # document's pinned
                                                       # snapshot hash and
                                                       # check evidence spans

Each document is verified against its own pinned commit, so historical slices
remain valid while current documents are checked against a hash derivable
from the source checkout.

Requires: python3, jsonschema (pip install jsonschema).
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "case.schema.json"


def load_documents():
    docs = []
    for path in sorted((ROOT / "cases").glob("*.json")):
        with open(path, encoding="utf-8") as handle:
            docs.append((path, json.load(handle)))
    return docs


def validate_schema(docs):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    failures = 0
    for path, doc in docs:
        errors = sorted(validator.iter_errors(doc), key=lambda e: list(e.path))
        if errors:
            failures += len(errors)
            print(f"FAIL {path.name}")
            for err in errors:
                location = ".".join(str(part) for part in err.path) or "<root>"
                print(f"  {location}: {err.message}")
        else:
            print(f"PASS {path.name}: {len(doc['cases'])} cases, "
                  f"snapshot {doc['source_snapshot']['commit'][:12]}")
    return failures


def recompute_snapshot_hash(source_repo, commit):
    out = subprocess.run(
        ["git", "archive", "--format=tar", commit],
        cwd=source_repo,
        check=True,
        capture_output=True,
    )
    return hashlib.sha256(out.stdout).hexdigest()


def check_snapshots(docs, source_repo):
    """Each document is verified against its own pinned commit, so historical
    slices remain valid while current documents are checked against a hash
    derivable from the repository."""
    failures = 0
    for path, doc in docs:
        commit = doc["source_snapshot"]["commit"]
        try:
            archive_sha = recompute_snapshot_hash(source_repo, commit)
        except subprocess.CalledProcessError as err:
            print(f"FAIL {path.name}: pinned commit {commit[:12]} not reachable "
                  f"in the source checkout ({err})")
            failures += 1
            continue
        if doc["source_snapshot"]["sha256"] != archive_sha:
            print(f"FAIL {path.name}: sha256 mismatch — documented "
                  f"{doc['source_snapshot']['sha256'][:12]}..., archive "
                  f"{archive_sha[:12]}... for pinned {commit[:12]}")
            failures += 1
        else:
            print(f"PASS {path.name}: snapshot sha256 matches archive of {commit[:12]}")
    return failures


def check_evidence_spans(docs, source_repo, current_only=True):
    """Confirm each evidence span points inside its file's line count.

    For historical snapshots the line counts of the current checkout are not
    authoritative; pass --all-snapshots with a matching checkout to check a
    specific slice against its own tree.
    """
    failures = 0
    for path, doc in docs:
        for case in doc["cases"]:
            for ev in case["evidence"]:
                file_path = source_repo / ev["file"]
                if not file_path.exists():
                    print(f"FAIL {path.name} {case['case_id']}: missing file {ev['file']}")
                    failures += 1
                    continue
                lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
                if ev["end_line"] > len(lines):
                    print(f"FAIL {path.name} {case['case_id']}: {ev['file']} has "
                          f"{len(lines)} lines, span ends at {ev['end_line']}")
                    failures += 1
                elif ev["start_line"] > ev["end_line"]:
                    print(f"FAIL {path.name} {case['case_id']}: inverted span "
                          f"{ev['start_line']}-{ev['end_line']} in {ev['file']}")
                    failures += 1
    if failures == 0:
        print("PASS all evidence spans are within their files")
    return failures


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-repo", type=Path, default=None,
                        help="path to a checkout of the benchmark source repo")
    args = parser.parse_args(argv)

    docs = load_documents()
    if not docs:
        print("FAIL: no case documents found under cases/")
        return 1
    failures = validate_schema(docs)
    if args.source_repo:
        failures += check_snapshots(docs, args.source_repo)
        failures += check_evidence_spans(docs, args.source_repo)
    print(f"\n{'PASS' if failures == 0 else 'FAIL'}: {failures} problem(s)")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
