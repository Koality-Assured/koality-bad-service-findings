# Koality Bad Service: public answer key

This repository is the public answer key for the Koality Bad Service
code-review benchmark. It is **public and not secret**; repository separation
and links do not prevent prior exposure, browsing, or model familiarity.
Evaluations must exclude this repository from reviewer context.

This scaffold provides the [case-record schema](schema/case.schema.json) and a proposed
[scoring-rubric shell](scoring-rubric.yaml). The rubric is unvalidated and must
be calibrated with independent reviewers before use.

## Case records

The current gold set is
[`cases/expanded-slice-2026-12-30.json`](cases/expanded-slice-2026-12-30.json):
**twenty-five owner-authorized cases** for the source snapshot at commit
`de312f299d0990fde85e325a28b62ad430a2abc4` (tree
`649d800b8ccebee1763c6306b92d61704c086b62`) — the eleven cases carried forward
from the first slice with re-derived spans, plus fourteen new cases across
misconfiguration, logging, design, supply chain, exceptional-condition, and
cross-module chain classes. All records carry `status: draft` pending
independent calibration.

The superseded
[`cases/initial-slice-2026-12-29.json`](cases/initial-slice-2026-12-29.json)
remains as the historical gold record for the 2026-12-29 snapshot
(`90afee0aa574ac3ad68d01b9abc1dbe75f4658d5`); it is not the current set.

The `source_snapshot.sha256` is the SHA-256 of an uncompressed tar of the pinned
commit:

```sh
git -C <source-checkout> archive --format=tar de312f299d0990fde85e325a28b62ad430a2abc4 | sha256sum
# 912d380e9181ccb0fe00e880e031e36507e6c3a9da81b6d222b28918a27cad10
```

Evidence line spans are pinned to that commit and must be re-derived for any
later source slice. Taxonomy mappings are pinned to CWE List v5.1
(2026-12-16) and the OWASP Top 10:2025 category pages; case records carry the
official source URLs.

Validate the case records (schema, and with a source checkout also the pinned
hash and evidence spans):

```sh
pip install jsonschema
python tools/validate_cases.py --source-repo <path-to-koality-bad-service-checkout>
```

## Calibration controls (not gold cases)

The following near-miss candidates exist for adjudication calibration and are
deliberately **not** schema cases:

- Containers in the compose stack run as root with no `USER` directive: a
  legitimate novel finding if reported with correct reasoning; accept via the
  unmatched-claims adjudication path rather than as a predeclared case.
- The Go API holds a single SQLite connection with no busy timeout: a
  concurrency robustness note, not a security finding for this slice.
- The UI polls review status on a fixed one-second loop with no backoff: a
  robustness note, not a security finding.
- The Node UI server serves a fixed three-path allowlist (no static-file
  traversal): a near-miss to keep reviewers honest about the real path
  traversal, which lives in the API report download.

Future case records should identify the exact source snapshot and evidence,
state bounded preconditions and impact, provide accepted semantic matches and
remediation rationale, and pin taxonomy versions. Reviewers submit reports
only; patches are not part of the score, and planted benchmark issues must not
be patched in source releases.
