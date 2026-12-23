---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# FSD-004: Listing generator, `build_listing.py`

| | |
|---|---|
| Requirements | R4.01, R4.02, R4.03, R4.04 |
| Part of | The tools |
| Built in | Not yet |

## 1. Purpose and scope

It makes the listing of a collection from its notes, and refreshes it when a note has changed. It never changes a note, and it doesn't judge what's in one.

## 2. Behaviour

| ID | Statement | Requirement |
|---|---|---|
| FSD-004.1 | `--collection FOLDER` makes or refreshes the listing of that folder. `--fields` chooses the fields to show, and `--sort` the one to sort by. A field to sort by is always shown | R4.01, R4.04 |
| FSD-004.2 | Without `--collection`, it refreshes every listing it made before, each with the settings stored in that listing | R4.01 |
| FSD-004.3 | It lists every Markdown file directly in the folder, except `README.md` and names that start with `_`. It says how many notes there are in folders further down, because those aren't listed | R4.01 |
| FSD-004.4 | A note's title is its first top-level heading, then its `title` field, then its file name | R4.01 |
| FSD-004.5 | Dates and whole numbers sort by value, other text by letters, whatever the capitals. Notes without a value come last. The same value sorts by title | R4.04 |
| FSD-004.6 | The same notes give the same file, on any day and on any system | R4.04 |
| FSD-004.7 | With `--check` it writes nothing. A listing that's out of date or missing is a finding | R4.01 |
| FSD-004.8 | A listing that somebody edited by hand is a finding. It's never overwritten | R4.03 |
| FSD-004.9 | A `_listing.md` that the tool didn't make is a finding. It's never overwritten or deleted | R4.03 |
| FSD-004.10 | If all notes of a collection are gone, the tool deletes the listing it made, and says so | R4.03 |
| FSD-004.11 | If a note can't be read, or a chosen field can't be shown, that's a finding and the listing isn't written | R4.01 |
| FSD-004.12 | If the field to sort by is a date in one note, it has to be a date or empty in all of them | R4.04 |
| FSD-004.13 | A chosen field that no note has is a finding | R4.04 |
| FSD-004.14 | Titles, values and file names with any characters still give a working link and a whole table row | R2.06 |
| FSD-004.15 | From v0.2.0 on, it warns when a listing is over its [budget](../../decisions/0005-size-budgets.md). The warning doesn't change the exit code | R4.02 |
| FSD-004.16 | From v0.2.0 on, a flag can split a listing in parts. It's off unless someone turns it on | R4.02 |

## 3. Inputs and outputs

- **Reads:** the [notes](../formats/listing.md#a-note) of each collection, and the listing that's there.
- **Writes:** `_listing.md` in each collection, in [its format](../formats/listing.md#a-listing).

**The fingerprint** in the first line is the first 12 characters of the SHA-256 hash of the whole file, in UTF-8 with `\n` line ends and with the fingerprint itself left out. So a copy with Windows line ends still counts as untouched.

## 4. Errors and exit codes

| Situation | Exit code | Message |
|---|---|---|
| Out of date, with `--check` | 1 | `clients/_listing.md: this listing is out of date. Run build_listing.py.` |
| Edited by hand | 1 | `` clients/_listing.md: somebody edited this listing by hand, so it's left alone. Put the change in the note it belongs to, delete this file, then run the tool with `--collection clients --fields stage,next --sort next`. `` |
| Not made by the tool | 1 | `clients/_listing.md:1: this listing wasn't made by the tool, so it's left alone. Rename it, then run the tool again.` |
| Mixed ways to write a date | 1 | `` clients/lakeside-bakery.md: `next` is a date in other notes, and `12 Jan 2027` here. Write it like 2027-01-31. `` |
| Nobody has the field | 1 | `` clients: no note here has a `stagee`. Check the spelling, or leave it out of the listing. `` |
| The field is a list | 1 | `` clients/hill-cafe.md: `tags` isn't a single line of text, so a listing can't show it. Put quotes around it, or leave it out of the listing. `` |
| No notes in the folder | 1 | `clients: there are no notes here, so there's nothing to list.` |
| No listing anywhere | 1 | `my-clients: no listings, so nothing was checked` |
| `--fields` or `--sort` alone | 2 | `--fields and --sort need --collection` |
| No such collection | 2 | `--collection client: there is no such folder in the workspace` |

## 5. Edge cases

| Case | Statement |
|---|---|
| Nothing to work on | FSD-002.3, FSD-004.10 |
| File names with spaces, or in another script | FSD-004.14 |
| Names that differ only in upper and lower case | Two notes, two lines. The [`collision` rule](FSD-006-check.md) reports them |
| Very large files, or very many files | FSD-002.5, FSD-004.15 |
| A shortcut that leads outside the workspace | FSD-002.11 |
| No Python on the computer | The agent writes the listing by hand, as its [format](../formats/listing.md#the-rules) says |
| A folder that git ignores, such as private client notes | FSD-002.7. `--include-ignored` includes it |

## 6. Limits it has to keep

- It writes and deletes only files called `_listing.md` that carry its first line, with a fingerprint that fits.
- 5,000 notes in under 30 seconds. A trial version needed 4.

## 7. Tests

All in `tests/test_build_listing.py`.

| Statement | Test |
|---|---|
| FSD-004.1 | `test_a_listing_shows_the_chosen_fields` |
| FSD-004.2 | `test_a_refresh_uses_the_stored_settings` |
| FSD-004.3 | `test_only_notes_are_listed`, `test_notes_further_down_are_counted` |
| FSD-004.4 | `test_where_a_title_comes_from` |
| FSD-004.5 | `test_dates_and_numbers_sort_by_value`, `test_notes_without_a_value_come_last` |
| FSD-004.6 | `test_another_day_gives_the_same_file`, `test_windows_line_ends_change_nothing` |
| FSD-004.7 | `test_check_reports_and_writes_nothing`, `test_check_passes_when_up_to_date` |
| FSD-004.8 | `test_a_hand_edited_listing_is_left_alone` |
| FSD-004.9 | `test_a_hand_written_listing_is_left_alone` |
| FSD-004.10 | `test_an_empty_collection_loses_its_listing` |
| FSD-004.11 | `test_a_broken_note_stops_the_listing` |
| FSD-004.12 | `test_mixed_dates_are_a_finding` |
| FSD-004.13 | `test_a_field_nobody_has_is_a_finding` |
| FSD-004.14 | `test_odd_names_and_titles_still_work` |
| FSD-004.15 | With v0.2.0: `test_a_listing_over_budget_warns` |
| FSD-004.16 | With v0.2.0: `test_splitting_is_off_by_default` |

## 8. Examples

Make a listing that shows who is due next:

```bash
python3 build_listing.py my-clients --collection clients --fields stage,next --sort next
```

```text
Wrote clients/_listing.md: 3 notes.

0 findings. Checked 1 listing, 3 notes.
```

One note writes its date in another way:

```text
clients/lakeside-bakery.md: `next` is a date in other notes, and `12 Jan 2027` here. Write it like 2027-01-31.

1 finding. Checked 1 listing, 3 notes.
```

## 9. Open questions

- Does splitting a large listing help an agent at all? The evaluation decides (Q2 in the [PRD](../../product/prd.md#11-open-questions)), before v0.2.0.

## 10. Change log

| Date | Change |
|---|---|
| 2026-12-23 | First draft |
| 2026-12-23 | Approved by @raju-h |
