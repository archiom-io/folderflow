# Find

## Reads

- `inputs/`: any new names the person brought, such as a list. There may be none.
- [Clients](../../clients/): start with the listing, `_listing.md`, if there is one.
- [Template for a note](../../kit/templates/client.md)

## Does

1. For each new name, look whether there's a note already. If not, make one. Use only what the person's list says.
2. Set its stage from the list. Someone who wants no messages gets `no contact`, and someone who is a client already gets `client`. Everyone else gets `found`.
3. Set its `next` to the day the list names. If it names none, take today, and say that you assumed it.
4. List as new everyone with `stage: found`, also from earlier runs. List as due everyone else whose `next` is today or earlier. List those with `stage: approved` apart: their message is written already, and waits to be sent.
5. Leave out everyone with `stage: no contact` or `stage: not a fit`, and say who that is.
6. Update the listing.

## Writes

- `01-find/this-week.md`: who is new, who is due, and whose message waits to be sent, each with a link to their note.
- A new note for each new lead, and the listing, in [clients](../../clients/).

## Gate

- Checker: person
- Every name on the person's list is in this week's file, or it says why not.
- Nobody who wants no messages is listed as new or due.
- Nobody was added from a website.

## Write scope

- [Clients](../../clients/)
