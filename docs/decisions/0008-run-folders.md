---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Give every run a folder of its own

## Context and Problem Statement

A flow is run again and again. Where does each run put its results, so that last week's work isn't overwritten and you can still see what it was made from? This is about R6.03 and R10.10.

## Considered Options

- One folder per run, `runs/<name>/`, with a record of what went in
- The results inside each stage's folder, replaced every time
- A git branch or commit per run
- A small database

## Decision Outcome

Chosen option: "one folder per run", because it needs nothing but a file manager and keeps every result.

A run writes only to its own folder. If a stage also has to add to a collection, such as a new client note, its brief says so in the [write scope](../specs/formats/brief.md#the-write-scope). The [run record](../specs/formats/run-record.md) lists every input with a fingerprint of its content. Files over 16 MB, such as footage, are recorded with their size and date instead.

### Consequences

- Good, because two runs never write to the same file.
- Good, because a result can be traced back to what it was made from.
- Bad, because the folders add up. The person decides which old runs to delete.
- Bad, because the date of a large file can change when it's copied. The status tool then says that the date differs, not that the file changed.
- We'd think again if people lost track among many runs.

## Facts used

- The method we build on makes every step visible, but doesn't record what a result was made from [[1]](../research/citations.md#1).
- Measured on our test computer on 2026-12-23: reading and hashing a file took about three seconds per gigabyte.
- Python can hash a file without loading all of it since version 3.11 [[hashlib]](../research/citations.md#hashlib).
