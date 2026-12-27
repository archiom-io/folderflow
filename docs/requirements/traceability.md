---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Traceability

For every requirement: which spec says how it has to work, what proves it, and which version brings it.

A script makes the table from the [requirements](requirements.md), the [specs](../README.md#specs-how-each-part-behaves) and the first words of each test's docstring. Run it again after you change one of them:

```bash
python3 tools/build_traceability.py
```

On Windows, start the line with `py` instead of `python3`.

If something is missing, it says what and where, and leaves the table alone. CI runs the same check on every pull request (R9.03).

## How to read the table

- **Spec** shows the numbers of the statements that belong to the requirement. `FSD-001: 1, 3–5` stands for FSD-001.1 and FSD-001.3 to FSD-001.5. Where it says `none`, the [second table](#requirements-without-a-spec) says why.
- **Tests** shows the files with the tests. `WT-04` is a [walkthrough](../specs/test-plan-v0.1.md#walkthroughs), and `a person` means that someone has to look.
- **`planned`** means that the test isn't written yet, and `more planned` that some of them aren't.

A planned test may wait, but not for ever. It counts as missing once its version is in the [changelog](../../CHANGELOG.md), or once another test of the same statement exists.

## Every requirement

<!-- Table: start. tools/build_traceability.py writes it, so don't edit it. -->

| R-ID | Priority | Spec | Tests | Release |
|---|---|---|---|---|
| R1.01 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 1, 5–6, 8; [FSD-006](../specs/fsd/FSD-006-check.md): 2, 4 | [test_check.py](../../tests/test_check.py), [test_presets.py](../../tests/test_presets.py), WT-01, WT-02, WT-08 | v0.1.0 |
| R1.02 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 6, 39; [FSD-006](../specs/fsd/FSD-006-check.md): 5 | [test_check.py](../../tests/test_check.py), [test_common.py](../../tests/test_common.py), [test_presets.py](../../tests/test_presets.py), [test_repo_rules.py](../../tests/test_repo_rules.py), WT-01 | v0.1.0 |
| R1.03 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 4, 6, 9; [FSD-006](../specs/fsd/FSD-006-check.md): 6–7, 9 | [test_check.py](../../tests/test_check.py), [test_common.py](../../tests/test_common.py), [test_presets.py](../../tests/test_presets.py), WT-01, WT-03 | v0.1.0 |
| R1.04 | S | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 6, 13; [FSD-006](../specs/fsd/FSD-006-check.md): 10–11 | [test_check.py](../../tests/test_check.py), [test_presets.py](../../tests/test_presets.py), WT-01, WT-03 | v0.1.0 |
| R1.05 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 4, 10–12; [FSD-006](../specs/fsd/FSD-006-check.md): 8, 12–14 | [test_check.py](../../tests/test_check.py), [test_common.py](../../tests/test_common.py), WT-01, WT-03 | v0.1.0 |
| R1.06 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 2, 14, 16, 18; [FSD-006](../specs/fsd/FSD-006-check.md): 16, 21 | [test_check.py](../../tests/test_check.py), [test_repo_rules.py](../../tests/test_repo_rules.py), WT-04 | v0.1.0 |
| R1.07 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 16; [FSD-006](../specs/fsd/FSD-006-check.md): 15–16 | [test_check.py](../../tests/test_check.py), [test_repo_rules.py](../../tests/test_repo_rules.py), WT-04 | v0.1.0 |
| R1.08 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 7; [FSD-006](../specs/fsd/FSD-006-check.md): 3 | [test_check.py](../../tests/test_check.py), WT-01 | v0.1.0 |
| R1.09 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 37 | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R1.10 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 38 | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R1.11 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 15, 19; [FSD-006](../specs/fsd/FSD-006-check.md): 17–18 | [test_check.py](../../tests/test_check.py), [test_repo_rules.py](../../tests/test_repo_rules.py), WT-04 | v0.1.0 |
| R2.01 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 1–2, 4–5 | [test_build_listing.py](../../tests/test_build_listing.py), [test_check.py](../../tests/test_check.py), [test_common.py](../../tests/test_common.py) | v0.1.0 |
| R2.02 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 3; [FSD-003](../specs/fsd/FSD-003-check-links.md): 12; [FSD-005](../specs/fsd/FSD-005-verify-quotes.md): 14 | [test_build_listing.py](../../tests/test_build_listing.py), [test_check.py](../../tests/test_check.py), [test_check_links.py](../../tests/test_check_links.py), [test_common.py](../../tests/test_common.py), [test_verify_quotes.py](../../tests/test_verify_quotes.py) | v0.1.0 |
| R2.03 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 6 | [test_common.py](../../tests/test_common.py), [test_repo_rules.py](../../tests/test_repo_rules.py), [test_tools.py](../../tests/test_tools.py) | v0.1.0 |
| R2.04 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 7–8 | [test_common.py](../../tests/test_common.py) | v0.1.0 |
| R2.05 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 10 | [test_common.py](../../tests/test_common.py), [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R2.06 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 14, 17; [FSD-004](../specs/fsd/FSD-004-build-listing.md): 14; [FSD-007](../specs/fsd/FSD-007-status-and-runs.md): 7 | [test_build_listing.py](../../tests/test_build_listing.py), [test_check.py](../../tests/test_check.py), [test_check_links.py](../../tests/test_check_links.py), [test_common.py](../../tests/test_common.py), [test_new_run.py](../../tests/test_new_run.py), [test_status.py](../../tests/test_status.py) | v0.1.0 |
| R2.07 | S | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 15–16 | [test_common.py](../../tests/test_common.py) | v0.1.0 |
| R2.08 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 9, 11–13, 19; [FSD-003](../specs/fsd/FSD-003-check-links.md): 8; [FSD-006](../specs/fsd/FSD-006-check.md): 20; [FSD-007](../specs/fsd/FSD-007-status-and-runs.md): 15 | [test_check.py](../../tests/test_check.py), [test_check_links.py](../../tests/test_check_links.py), [test_common.py](../../tests/test_common.py), [test_new_run.py](../../tests/test_new_run.py), [test_status.py](../../tests/test_status.py), [test_verify_quotes.py](../../tests/test_verify_quotes.py) | v0.1.0 |
| R3.01 | M | [FSD-003](../specs/fsd/FSD-003-check-links.md): 1, 5–7, 9–11, 13 | [test_check_links.py](../../tests/test_check_links.py) | v0.1.0 |
| R3.02 | M | [FSD-003](../specs/fsd/FSD-003-check-links.md): 2–4 | [test_check_links.py](../../tests/test_check_links.py) | v0.1.0 |
| R3.03 | S | [FSD-003](../specs/fsd/FSD-003-check-links.md): 14 | [test_check_links.py](../../tests/test_check_links.py) | v0.1.0 |
| R4.01 | M | [FSD-004](../specs/fsd/FSD-004-build-listing.md): 1–4, 7, 11 | [test_build_listing.py](../../tests/test_build_listing.py) | v0.1.0 |
| R4.02 | S | [FSD-004](../specs/fsd/FSD-004-build-listing.md): 15–16 | planned | v0.2.0 |
| R4.03 | M | [FSD-002](../specs/fsd/FSD-002-cli-common.md): 18; [FSD-004](../specs/fsd/FSD-004-build-listing.md): 8–10 | [test_build_listing.py](../../tests/test_build_listing.py), [test_common.py](../../tests/test_common.py) | v0.1.0 |
| R4.04 | M | [FSD-004](../specs/fsd/FSD-004-build-listing.md): 1, 5–6, 12–13 | [test_build_listing.py](../../tests/test_build_listing.py) | v0.1.0 |
| R5.01 | M | [FSD-005](../specs/fsd/FSD-005-verify-quotes.md): 1–3, 5–6, 10–13 | [test_verify_quotes.py](../../tests/test_verify_quotes.py) | v0.1.0 |
| R5.02 | M | [FSD-005](../specs/fsd/FSD-005-verify-quotes.md): 7, 9 | [test_verify_quotes.py](../../tests/test_verify_quotes.py) | v0.1.0 |
| R5.03 | M | [FSD-005](../specs/fsd/FSD-005-verify-quotes.md): 4, 8 | [test_verify_quotes.py](../../tests/test_verify_quotes.py) | v0.1.0 |
| R5.04 | L | none | planned | v0.4.0 |
| R6.01 | M | [FSD-006](../specs/fsd/FSD-006-check.md): 1 | [test_check.py](../../tests/test_check.py) | v0.1.0 |
| R6.02 | M | [FSD-007](../specs/fsd/FSD-007-status-and-runs.md): 9–11, 13–14 | [test_common.py](../../tests/test_common.py), [test_status.py](../../tests/test_status.py) | v0.1.0 |
| R6.03 | S | [FSD-007](../specs/fsd/FSD-007-status-and-runs.md): 1–6, 8, 12 | [test_common.py](../../tests/test_common.py), [test_new_run.py](../../tests/test_new_run.py), [test_status.py](../../tests/test_status.py) | v0.1.0 |
| R6.04 | L | none | planned | later |
| R7.01 | S | none | planned | v0.2.0 |
| R7.02 | S | none | planned | v0.2.0 |
| R8.01 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py), [test_tools.py](../../tests/test_tools.py) | v0.1.0 |
| R8.02 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 39 | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R8.03 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R8.04 | M | none | a person | v0.1.0 |
| R8.05 | M | none | a person | v0.1.0 |
| R8.06 | S | none | planned | v0.2.0 |
| R9.01 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py), a person | v0.1.0 |
| R9.02 | M | none | a person | v0.1.0 |
| R9.03 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py), [test_tools.py](../../tests/test_tools.py) | v0.1.0 |
| R9.04 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.05 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.06 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.07 | S | none | [test_repo_rules.py](../../tests/test_repo_rules.py), [test_tools.py](../../tests/test_tools.py) | v0.1.0 |
| R9.08 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py), a person | v0.1.0 |
| R9.09 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.10 | S | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.11 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.12 | S | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.13 | S | none | [test_repo_rules.py](../../tests/test_repo_rules.py), a person | v0.1.0 |
| R9.14 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R9.15 | M | none | a person | v0.1.0 |
| R10.01 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 3, 21, 24–25; [FSD-006](../specs/fsd/FSD-006-check.md): 19 | [test_check.py](../../tests/test_check.py), [test_presets.py](../../tests/test_presets.py), WT-01, WT-02 | v0.1.0 |
| R10.02 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 22–23 | [test_presets.py](../../tests/test_presets.py), [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R10.03 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 23 | [test_presets.py](../../tests/test_presets.py) | v0.1.0 |
| R10.04 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 17, 20, 29; [FSD-006](../specs/fsd/FSD-006-check.md): 16 | [test_check.py](../../tests/test_check.py), [test_presets.py](../../tests/test_presets.py), [test_repo_rules.py](../../tests/test_repo_rules.py), WT-04, WT-05 | v0.1.0 |
| R10.05 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 34 | WT-06 | v0.1.0 |
| R10.06 | M | none | [test_repo_rules.py](../../tests/test_repo_rules.py), WT-09 | v0.1.0 |
| R10.07 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 27 | a person | v0.1.0 |
| R10.08 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 28 | [test_presets.py](../../tests/test_presets.py) | v0.1.0 |
| R10.09 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 35–36 | WT-07 | v0.1.0 |
| R10.10 | S | [FSD-007](../specs/fsd/FSD-007-status-and-runs.md): 3 | [test_new_run.py](../../tests/test_new_run.py) | v0.1.0 |
| R10.11 | S | none | [test_repo_rules.py](../../tests/test_repo_rules.py) | v0.1.0 |
| R10.12 | S | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 30 | planned | v0.2.0 |
| R10.13 | M | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 23, 26 | [test_presets.py](../../tests/test_presets.py), WT-02 | v0.1.0 |
| R10.14 | L | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 31 | planned | v0.3.0 |
| R10.15 | L | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 32 | planned | v0.4.0 |
| R10.16 | L | [FSD-001](../specs/fsd/FSD-001-skill-method.md): 33 | planned | v0.4.0 |

**73 requirements:** 63 for v0.1.0, 5 for v0.2.0, 1 for v0.3.0, 3 for v0.4.0, 1 for later.

**139 statements in the specs:** 110 tested, 23 for people to check, 6 with tests still planned.

<!-- Table: end. -->

## Requirements without a spec

People write this table. When a requirement gets its spec, take it out of here.

| Requirement | Why it has no spec | What checks it |
|---|---|---|
| R8.01, R8.03, R9.03 to R9.07, R9.09 to R9.12, R9.14, R10.11 | It's about how we work | Tests |
| R9.08, R9.13 | It's about how we work | Tests, and a person before each release |
| R8.04 | It's about how we work | A person, in every review |
| R8.05 | It's about how we work | A person, before each release |
| R9.01 | It's about how we work | A person: the lead maintainer approves the PRD |
| R9.02 | It's about how we work | A person, before the code is written. The script makes sure that every statement names its tests |
| R9.15 | It's about how we work | A person, who reads the active rules back from GitHub before each release |
| R10.06 | A script makes the ZIP, and [ADR-0012](../decisions/0012-build-releases-by-hand.md) says why | WT-09, and `test_the_zip_has_the_skill_at_its_root` in `tests/test_repo_rules.py` |
| R7.01, R7.02 | FSD-008 comes first, before the code for v0.2.0 | Settled in the spec |
| R8.06 | FSD-009 comes first, before the evaluation for v0.2.0 | Settled in the spec |
| R5.04 | FSD-010 comes first, before the code for v0.4.0 | Settled in the spec |
| R6.04 | No version is planned for it yet | Settled in the spec |
