# Adopt mode

This brings an existing folder into folderflow without losing anything. Keep to the order. **Nothing changes before step 6.** Until then you only read, and write in one new folder, `_adopt/`.

If you can't finish, stop after any step and say where you are.

## 1. Ask for the backup

This comes first, before you make a plan. Say:

> "Before I change anything: where is your backup? A copy of the whole folder is enough. Tell me what it's called."

Then stop until they name one.

- **A copy** made in the file manager counts: copy the folder, and paste it beside the old one. So does a commit, if the folder is in git and nothing is left uncommitted. If they ask you to make the copy, do it, and tell them its name.
- **"Just start" isn't a backup.** Say that you can't start without one, because moving files can go wrong, and explain how to make the copy.
- **Can you see the copy?** Compare how many files it has with the folder. If it has fewer, say so before you go on.
- **Is the folder synced online?** Mention that every move will show up on their other devices too.

## 2. Record every file and every link

You need this later to prove that nothing got lost. Make the folder `_adopt/`, then run the link checker, with the path to this skill's folder in front:

```text
python3 scripts/check_links.py FOLDER --include-templates --include-ignored --graph _adopt/links-before.json
```

The path after `--graph` starts from the top of the folder, so leave `FOLDER` out of it.

It may find broken links. They were broken before you came, so count them and carry on. It stops with 1 then, and still writes the file. If it stops with 2, it wrote nothing: read what it says and put that right first.

**Without Python,** write the list by hand in `_adopt/links-before.md`: every file with its size, and every link with the file it's in and the file it leads to. If there are too many to do that with care, say so and stop here.

The tool reads links in Markdown files only. Word files, spreadsheets, web pages and other apps' projects can point to files too, and you can't see that. Ask the person which of these they have.

## 3. Find what mustn't move

These stay where they are, with the names they have:

| Kind | Which files |
|---|---|
| Video | `.mp4` `.mov` `.m4v` `.mkv` `.avi` `.mxf` `.mts` `.m2ts` `.webm` `.braw` `.r3d` |
| Sound | `.wav` `.aif` `.aiff` `.mp3` `.m4a` `.flac` `.ogg` |
| Pictures | `.jpg` `.jpeg` `.png` `.heic` `.tif` `.tiff` `.gif` `.webp` `.svg` `.dng` `.cr2` `.cr3` `.nef` `.arw` `.raf` `.orf` `.rw2` `.xmp` |
| Editing projects | `.prproj` `.drp` `.fcpbundle` `.aep` `.kdenlive` `.osp` `.mlt` `.veg` `.als` `.logicx` `.flp` `.ptx` `.cpr` `.rpp` `.aup3` `.band` `.lrcat` `.cocatalog` `.psd` `.psb` `.ai` `.indd` `.xcf` `.kra` `.blend` `.afphoto` `.afdesign` `.afpub` |
| Whatever a project may need | Everything in the same folder as an editing project, and in the folders below it |
| What the person or the preset adds | For example receipts, or signed contracts |

Capital letters don't matter here: `.MP4` is a video too. Never move a folder that has one of these anywhere in it. Move the other files out of it one by one instead, or leave them.

Also leave alone:

- **Program code.** In a folder with code, only documents move, unless the person asks for more.
- **A shortcut that leads out of the folder.** Say that it's there.
- **Names that note apps look for.** If a file has links such as `[[bakery]]`, the files they find by name keep their names.

## 4. Write the move list

Choose the layout first, and a preset if one fits. Then write `_adopt/move-list.md`:

```markdown
---
backup: my-clients-copy, next to this folder
approved: no
---

# Move list

## Moves

| From | To | Linked from |
|---|---|---|
| `readme.md` | `AGENTS.md` | |
| `notes/` | `clients/` | `readme.md` |
| `final v2.docx` | `kit/offer.docx` | |

## Rewritten

- `readme.md`: becomes the entry file.

## Name clashes

None.

## Protected files

- `receipts/`: the bookkeeper's.

## How to go back

1. Rename this folder to `my-clients-new`.
2. Rename the copy `my-clients-copy` to `my-clients`.
```

- **Moves:** one line per file or folder, as paths from the top of the folder. A folder ends with a slash, and everything in it moves along.
- **Rewritten:** files whose text will change on purpose. An old `AGENTS.md` that isn't from folderflow is one of them, and so is a readme that becomes the entry file. Leave this part out if there are none.
- **Name clashes:** files that would end up with the same name, and what to do about each. `Notes.md` and `notes.md` clash too, because Windows and Macs take them for one file. Never let one replace the other. Write `None.` if there are none.
- **Protected files:** what you found in step 3, or `None.`
- **How to go back:** steps for a normal file manager, with the real names in them. Nothing is deleted, so the person can still change their mind. To look at something old, they only have to open the copy.

Move as little as you can. Files that aren't on the list stay where they are. That includes old versions and files that look useless: nothing gets deleted. Every new name has to work on Windows too, so leave out `: ? * < > | "`.

## 5. Show it, and wait for a yes

Check the list first, and fix what the tool finds:

```text
python3 scripts/check.py FOLDER
```

It says that only two rules ran. That's right as long as nothing has moved.

Show the list in your message, not only as a file. Name the protected files and the clashes, and read out the steps to go back. Say:

> "This is what I would move. Nothing has moved yet. Shall I go ahead?"

Then wait for a clear yes. If they want something changed, change the list and ask again. After the yes, set `approved: yes, 2027-01-04`, with today's date.

## 6. Move one file at a time

For every file on the list:

1. **Is there a file with that name already?** Then stop. That's a clash the list missed.
2. **Copy** it to its new place.
3. **Compare** the copy with the original: the same size, and the same content.
4. **Remove** the original only if they match.

Remove nothing else, apart from folders that are empty now because you moved everything out of them.

Then put the new files in: the kit, the briefs, and the entry file last.

## 7. Repair the links

Go through the links you recorded in step 2. A link has to change if its own file moved, or if the file it leads to did. Then record them once more:

```text
python3 scripts/check_links.py FOLDER --include-templates --include-ignored --graph _adopt/links-after.json
```

Compare the two lists, link by link. Every old link has to lead to the same file as before, at its new place. It isn't enough that it leads somewhere: a link that opens another client's note is worse than a broken one. Links in the files under "Rewritten" don't count here. The tool doesn't follow links such as `[[bakery]]`, so look at those yourself.

## 8. Check, and hand over

`check.py` compares the folder with the move list and with `links-before.json`. It finds lost files, and links that lead to the wrong item:

```text
python3 scripts/check.py FOLDER
```

Then go through this list, with the tool or by hand:

- [ ] Every file from step 2 is at its old place or its new one, and none is gone.
- [ ] Files whose text you didn't change still have the size they had.
- [ ] Protected files have the same place, name and size as before.
- [ ] No link is broken that worked before.
- [ ] The rules hold that the skill's page on checks lists.

**All fine?** Write `finished: ` and today's date in the header of the move list. Show the person the new folder, say which checks you couldn't do, and give them the sentence for next time. They can delete `_adopt/` and the backup when they're happy with it, not before they've opened a few files and any editing project themselves.

**Something's wrong?** Change nothing more. Say:

> "This didn't come out right, so I've stopped. Here is how to get the old folder back:"

Then give the steps from the move list, and say what went wrong.
