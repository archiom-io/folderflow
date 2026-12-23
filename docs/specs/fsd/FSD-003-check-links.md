---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# FSD-003: Link checker, `check_links.py`

| | |
|---|---|
| Requirements | R3.01, R3.02, R3.03 |
| Part of | The tools |
| Built in | Not yet |

## 1. Purpose and scope

It checks that every link in the workspace's Markdown files leads somewhere, and that each brief reads only files that will be there. It doesn't open web pages, and it can't tell whether a link leads to the right item: during a move, [`check.py`](FSD-006-check.md) does that.

## 2. Behaviour

| ID | Statement | Requirement |
|---|---|---|
| FSD-003.1 | It finds inline links, reference links, images, web addresses in angle brackets, and the `href` and `src` of HTML tags, in every `.md` file | R3.01 |
| FSD-003.2 | It finds them in headings, lists, tables and block quotes too | R3.02 |
| FSD-003.3 | It ignores everything in code blocks, whatever the length of their fence, in `code`, in HTML comments and in the file's header. A code block inside a list item or a quote ends where that item or quote ends, as on GitHub | R3.02 |
| FSD-003.4 | A code block or comment that never ends is a finding, because nothing after it can be checked | R3.02 |
| FSD-003.5 | A link starts from the folder of the file it's in. One that begins with `/` starts from the top of the workspace. Codes such as `%20` count as the character they stand for | R3.01 |
| FSD-003.6 | A link to something that isn't there is a finding | R3.01 |
| FSD-003.7 | Capital letters have to match, on every system | R3.01 |
| FSD-003.8 | A link that leads outside the workspace, or works on one computer only (`file:`, `C:\`), is a finding. The tool doesn't look at what's there | R2.08 |
| FSD-003.9 | `#a-section` has to match a heading of that Markdown file, by GitHub's rules, or an anchor written in HTML | R3.01 |
| FSD-003.10 | `#L12` or `#L12-L14` have to be lines the file has. With any other ending, such as `#page=3`, only the file is checked | R3.01 |
| FSD-003.11 | An empty link, or a reference link whose target is defined nowhere, is a finding | R3.01 |
| FSD-003.12 | It counts, and names as not checked: web and email links, links written as `[[name]]`, links to files that git ignores, and links through a shortcut that leads outside | R2.02 |
| FSD-003.13 | In a brief, every path in `code` under Reads starts with `inputs/`, or is something an earlier stage of the same flow writes | R3.01 |
| FSD-003.14 | `--graph FILE` writes every file and every link as JSON. The file has to be inside the workspace, and the tool replaces only one that it made | R3.03 |

## 3. Inputs and outputs

- **Reads:** every Markdown file that isn't skipped, and the names of all other files. It opens another file only to count its lines (FSD-003.10).
- **Writes:** nothing, or the file after `--graph`.

**What it understands as a link** follows CommonMark, the common definition of Markdown [[CommonMark]](../../research/citations.md#commonmark), with GitHub's tables [[GFM]](../../research/citations.md#gfm). Section names follow GitHub: lower case, spaces become hyphens, other punctuation goes, and a second heading with the same name gets `-1` [[GitHub writing guide]](../../research/citations.md#github-writing).

**The link graph:**

```json
{
  "tool": "check_links",
  "format": 1,
  "files": [{"path": "clients/hill-cafe.md", "bytes": 51}],
  "links": [
    {
      "from": "AGENTS.md", "line": 10, "text": "all clients", "target": "clients/_listing.md",
      "leads_to": "clients/_listing.md", "section": null, "state": "ok"
    }
  ]
}
```

`files` holds every file that wasn't skipped, not only Markdown. `state` is `ok`, `broken`, `web` or `not checked`. Links stand in the order they have in the file.

## 4. Errors and exit codes

| Situation | Exit code | Message |
|---|---|---|
| Leads to nothing | 1 | `` kit/voice.md:12: `rules/tone.md` leads to nothing: there is no kit/rules/tone.md. `` |
| Capitals differ | 1 | `` AGENTS.md:9: `Kit/voice.md` is spelled differently from kit/voice.md. Capitals count on some computers. `` |
| No such section | 1 | `` AGENTS.md:9: `kit/voice.md#tone` leads to a section that isn't there: kit/voice.md has no heading for `#tone`. `` |
| Past the end | 1 | `` sources/lee.md:14: `../texts/lee.txt#L90` goes past the end: texts/lee.txt has 62 lines. `` |
| Backwards range | 1 | `` sources/lee.md:14: `#L4-L3` isn't a range of lines: the first line comes first, as in `#L12-L14`. `` |
| Outside the workspace | 1 | `` AGENTS.md:9: `../offer.md` leads outside the workspace. Copy the file in, or link to a web page. `` |
| Works on one computer | 1 | `` AGENTS.md:9: `file:///home/kai/voice.md` only works on one computer. Use a path from this file. `` |
| Empty link | 1 | `AGENTS.md:9: this link is empty. Say where it leads, or remove it.` |
| Reference without a target | 1 | `` AGENTS.md:9: there is no line that starts with `[voice]:`, so this link leads nowhere. `` |
| Code block without an end | 1 | `kit/voice.md:5: a code block starts here and never ends, so nothing after it can be checked.` |
| Read before it's written | 1 | `` flow/02-script/BRIEF.md:5: `04-edit-plan/plan.md` is written by this stage or a later one, so it isn't there yet. `` |
| Not what that stage writes | 1 | `` flow/02-script/BRIEF.md:5: `01-idea/ideas.md` isn't something that 01-idea writes. Name a file from its "Writes" section. `` |
| Nobody writes it | 1 | `` flow/02-script/BRIEF.md:5: no earlier stage writes `kit/voice.md`. If the file stays the same from run to run, link to it instead. `` |
| No Markdown files | 1 | `photos: no Markdown files, so nothing was checked` |
| `--graph` outside the workspace | 2 | `--graph ../links.json: the file has to be inside the workspace` |
| `--graph` would replace another file | 2 | `--graph notes.json: this file exists, and check_links didn't make it` |

## 5. Edge cases

| Case | Statement |
|---|---|
| Nothing to work on | FSD-002.3 |
| File names with spaces, or in another script | FSD-003.5, FSD-002.14. `[Café](<Café Zoë.md>)` and `[Café](Café%20Zoë.md)` both work |
| Names that differ only in upper and lower case | FSD-003.7 |
| Very large files, or very many files | FSD-002.5 |
| A shortcut that leads outside the workspace | FSD-003.12 |
| No Python on the computer | The agent opens every link by hand, or says that links weren't checked: [FSD-001](FSD-001-skill-method.md) |
| A link to a file that git ignores | FSD-003.12. It's never "fine" on one computer and broken on the next |

## 6. Limits it has to keep

- It never uses the network, so a web page that's gone goes unnoticed.
- **Text indented by four spaces counts as text.** Markdown may treat it as code, but telling that apart from a list needs far more rules. If an example there is reported, put it in a fenced code block.
- Its time limit is in [FSD-002](FSD-002-cli-common.md#6-limits-it-has-to-keep).

## 7. Tests

All in `tests/test_check_links.py`.

| Statement | Test |
|---|---|
| FSD-003.1 | `test_every_kind_of_link_is_found` |
| FSD-003.2 | `test_links_in_headings_tables_lists_and_quotes` |
| FSD-003.3 | `test_code_of_any_fence_length_is_ignored`, `test_code_ends_with_its_list_item`, `test_comments_and_headers_are_ignored` |
| FSD-003.4 | `test_a_code_block_without_an_end_is_a_finding` |
| FSD-003.5 | `test_links_start_from_their_own_file`, `test_names_with_spaces_and_other_scripts` |
| FSD-003.6 | `test_a_missing_file_is_a_finding`, `test_a_present_file_passes` |
| FSD-003.7 | `test_capitals_have_to_match` |
| FSD-003.8 | `test_links_that_leave_the_workspace_are_findings` |
| FSD-003.9 | `test_sections_follow_github`, `test_a_missing_section_is_a_finding` |
| FSD-003.10 | `test_line_numbers_have_to_exist`, `test_other_endings_check_only_the_file` |
| FSD-003.11 | `test_empty_and_undefined_links_are_findings` |
| FSD-003.12 | `test_unchecked_links_are_counted` |
| FSD-003.13 | `test_a_brief_reads_only_what_is_there`, `test_a_brief_that_reads_ahead_is_a_finding` |
| FSD-003.14 | `test_graph_has_every_file_and_link`, `test_graph_stays_inside_and_replaces_only_its_own` |

## 8. Examples

It works:

```bash
python3 check_links.py my-clients
```

```text
0 findings. Checked 9 files, 13 links.
```

A brief reads a file that no stage writes:

```bash
python3 check_links.py studio-channel
```

```text
flow/02-script/BRIEF.md:5: `01-idea/ideas.md` isn't something that 01-idea writes. Name a file from its "Writes" section.

1 finding. Checked 11 files, 7 links.
```

## 9. Open questions

- Should links written as `[[name]]` be checked too? Some note apps use them, and also use them for notes that don't exist yet. The lead maintainer decides after the alpha (M4), from what testers bring.

## 10. Change log

| Date | Change |
|---|---|
| 2026-12-23 | First draft |
| 2026-12-23 | Approved by @raju-h |
