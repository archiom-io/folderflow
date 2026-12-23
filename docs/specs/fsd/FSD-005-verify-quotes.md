---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# FSD-005: Quote check, `verify_quotes.py`

| | |
|---|---|
| Requirements | R5.01, R5.02, R5.03 |
| Part of | The tools |
| Built in | Not yet |

## 1. Purpose and scope

It confirms that every quote stands, word for word, in the source it names. It doesn't judge whether a quote is fair, and it doesn't check quotation marks inside a paragraph. Numbers from tables (R5.04) get a spec of their own, FSD-010, before v0.4.0.

## 2. Behaviour

| ID | Statement | Requirement |
|---|---|---|
| FSD-005.1 | A quote is a block quote whose last paragraph is one link and nothing else. The tool finds them in every Markdown file | R5.01 |
| FSD-005.2 | Every word of the quote has to be in the source, in the same order | R5.01 |
| FSD-005.3 | If the link names lines, only those lines are searched | R5.01 |
| FSD-005.4 | What counts as the same words is what the [format](../formats/source-note.md#what-counts-as-the-same-words) says, in every language | R5.03 |
| FSD-005.5 | A quote can't start or end inside a word or a number | R5.01 |
| FSD-005.6 | Square brackets split a quote into parts. Each part has to be there, after the one before it. Such a quote has to name its lines | R5.01 |
| FSD-005.7 | A link that ends in anything but `#L3` or `#L3-L4` is a finding. So are line 0, a range that runs backwards, and a line the source doesn't have | R5.02 |
| FSD-005.8 | A quote, or a part of one, without a single letter or digit is a finding | R5.03 |
| FSD-005.9 | A source that isn't there, is a web page, or can't be read as text is a finding | R5.02 |
| FSD-005.10 | In a file with a header, a block quote without a source is a finding. Callouts such as `> [!NOTE]` are left out. In other files such quotes are counted | R5.01 |
| FSD-005.11 | With `--file PATH` only that file is checked, and every block quote in it needs a source. The flag can be repeated | R5.01 |
| FSD-005.12 | In captions (`.vtt`, `.srt`) the tool leaves out numbers, times and tags | R5.01 |
| FSD-005.13 | If the words aren't there, the message says where the quote and the source part ways, or that the words are on other lines | R5.01 |
| FSD-005.14 | If no quote has a source, nothing was checked | R2.02 |

## 3. Inputs and outputs

- **Reads:** every Markdown file that isn't skipped, and the sources that quotes name.
- **Writes:** nothing.

**How words are compared.** Both sides are put in the same form first: Unicode's composed form (NFC), so that an accent counts the same however it's stored [[UAX 15]](../../research/citations.md#uax-15). Not the compatibility form (NFKC), which would turn `10²` into `102`. Then the rest of the [table](../formats/source-note.md#what-counts-as-the-same-words) applies.

**Spaces.** Thai, Lao, Khmer and Burmese don't mark the ends of words with spaces, and neither do Chinese and Japanese [[UAX 14]](../../research/citations.md#uax-14) [[UAX 29]](../../research/citations.md#uax-29). A line break inside such text would look like a missing or an extra space, so spaces beside these characters don't count.

**Whole words.** A quote's first and last word have to be whole in the source as well. Letters, digits, hyphens and apostrophes hold a word together, and so do points, commas and colons between digits.

## 4. Errors and exit codes

| Situation | Exit code | Message |
|---|---|---|
| A changed word | 1 | `` sources/lee.md:10: `We stopped the trial in week five` isn't in texts/lee.txt on lines 3-4. The quote says `five`, the source says `six, not five, because two peo`. `` |
| Wrong lines | 1 | `` sources/lee.md:10: `We stopped the trial` isn't in texts/lee.txt on lines 1-2. It's elsewhere in that file, so the line numbers are wrong. `` |
| Backwards range | 1 | `` sources/lee.md:10: `#L4-L3` isn't a range of lines: the first line comes first, as in `#L12-L14`. `` |
| Past the end | 1 | `` sources/lee.md:10: `#L90` goes past the end: texts/lee.txt has 62 lines. `` |
| No source | 1 | `sources/lee.md:10: this quote doesn't say where it's from. End it with a link to its source.` |
| A gap without lines | 1 | `` sources/lee.md:10: a quote with a gap needs the lines it comes from, as in `#L12-L14`. `` |
| Nothing to look for | 1 | `sources/lee.md:10: there are no words to look for in this quote.` |
| No such source | 1 | `` sources/lee.md:10: the source `../texts/leo.txt` isn't there: there is no texts/leo.txt. `` |
| A web page | 1 | `` sources/lee.md:10: the source `https://example.com/lee` is a web page, and the tools never use the network. Save its text in the workspace and cite that. `` |
| A PDF | 1 | `sources/lee.md:10: the source papers/lee.pdf can't be read as text. Save its text beside it and cite that.` |
| No quotes | 1 | `my-review: no quotes with a source, so nothing was checked` |
| `--file` names nothing | 2 | `--file draft.md: there is no such file in the workspace` |

## 5. Edge cases

| Case | Statement |
|---|---|
| Nothing to work on | FSD-005.14 |
| File names with spaces, or in another script | FSD-003.5, FSD-005.4 |
| Names that differ only in upper and lower case | FSD-003.7: a source's name has to match |
| Very large files, or very many files | FSD-002.5 |
| A shortcut that leads outside the workspace | FSD-005.9 |
| No Python on the computer | The agent opens each source and compares by hand, or says that quotes weren't checked |
| A quote that begins after a shortened word, as in French *l'homme* | FSD-005.5. Quote the whole *l'homme* |

## 6. Limits it has to keep

- A source of 10 MB is searched in under 10 seconds. A trial version needed 2 to 4.
- It says "not found" rather than guess. There is no "almost the same".

## 7. Tests

All in `tests/test_verify_quotes.py`, with the texts in `tests/fixtures/sources/` and `tests/fixtures/unicode/`.

| Statement | Test |
|---|---|
| FSD-005.1 | `test_quotes_are_found_in_every_file` |
| FSD-005.2 | `test_the_exact_words_pass`, `test_a_changed_word_fails` |
| FSD-005.3 | `test_only_the_named_lines_count` |
| FSD-005.4 | `test_quotes_in_seven_languages`, `test_invented_quotes_fail_in_every_language` |
| FSD-005.5 | `test_half_a_word_fails` |
| FSD-005.6 | `test_a_gap_keeps_the_order`, `test_a_gap_needs_lines` |
| FSD-005.7 | `test_broken_line_ranges_fail` |
| FSD-005.8 | `test_a_quote_without_words_fails` |
| FSD-005.9 | `test_a_source_that_cannot_be_read_fails` |
| FSD-005.10 | `test_a_note_needs_a_source_for_every_quote`, `test_callouts_are_left_out` |
| FSD-005.11 | `test_one_file_can_be_checked_alone` |
| FSD-005.12 | `test_captions_are_read_without_their_times` |
| FSD-005.13 | `test_the_message_says_where_the_words_differ` |
| FSD-005.14 | `test_no_quotes_is_a_failure` |

The seven languages are English, Spanish, German, Chinese, Japanese, Korean and Thai.

## 8. Examples

It works:

```bash
python3 verify_quotes.py my-review
```

```text
0 findings. Checked 1 quote, 6 files.
```

Someone changed a word:

```text
sources/lee.md:10: `We stopped the trial in week five` isn't in texts/lee.txt on lines 3-4. The quote says `five`, the source says `six, not five, because two peo`.

1 finding. Checked 1 quote, 6 files.
```

## 9. Open questions

- None.

## 10. Change log

| Date | Change |
|---|---|
| 2026-12-23 | First draft |
| 2026-12-23 | Approved by @raju-h |
