# Find

## Reads

- `inputs/`: any new names the person brought, such as a list. There may be none.
- [Clients](../../clients/): start with the listing, `_listing.md`, if there is one.
- [Template for a note](../../kit/templates/client.md)

## Does

1. For each new name, look whether there's a note already. If not, make one with `stage: found`. Use only what the person's list says.
2. List everyone whose `next` is today or earlier.
3. Leave out everyone with `stage: no contact` or `stage: not a fit`.
4. Update the listing.

## Writes

- `01-find/this-week.md`: who is new, and who is due, each with a link to their note.
- A new note for each new lead, and the listing, in [clients](../../clients/).

## Gate

- Checker: person
- Every name on the person's list is in this week's file, or it says why not.
- Nobody was added from a website.

## Write scope

- [Clients](../../clients/)
