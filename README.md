# Koality Bad Service: public answer key

This repository is the public answer key for the Koality Bad Service
code-review benchmark. It is **public and not secret**; repository separation
and links do not prevent prior exposure, browsing, or model familiarity.
Evaluations must exclude this repository from reviewer context.

This interim scaffold contains no case records or actual findings. It provides
only the [case-record schema](schema/case.schema.json) and a proposed
[scoring-rubric shell](scoring-rubric.yaml). The rubric is unvalidated and must
be calibrated with independent reviewers before use.

Future case records should identify the exact source snapshot and evidence,
state bounded preconditions and impact, provide accepted semantic matches and
remediation rationale, and pin taxonomy versions. Reviewers submit reports
only; patches are not part of the score, and planted benchmark issues must not
be patched in source releases.
