# Find

## Reads

- `inputs/`: any new names the person brought, such as a list. If the entry file says where their list is, copy it in first.
- [Clients](../../clients/): start with the listing, `_listing.md`, if there is one.
- [Template for a note](../../kit/templates/client.md)
- [Rules for messages](../../kit/rules.md): when to follow up.

## Does

1. Is `inputs/` empty? Ask the person for new names. If there are none, and no notes either, stop and say that there's nobody to write to yet.
2. For each new name, look whether there's a note already. If not, make one. Use only what the person's list says.
3. Set the stage of each new note from the list. Someone who wants no messages gets `no contact`, and someone who is a client already gets `client`. Someone the person has written to gets `contacted`, or `talking` if they're in touch, such as with a call planned. Set `last-contact` too, if the list says when. Everyone else gets `found`. Notes that were there keep their stage, unless the list now says that someone wants no messages.
4. In each new note, set `next` to the day the list names. If it names none, take the follow-up day from the rules for someone who is `contacted`, counted from `last-contact`. For everyone else, or if that day isn't known, take today. Say that you assumed it. With `no contact`, it's always empty.
5. List those with `stage: approved` apart: their message is written already, and waits to be sent. Of the others, look at `next`. If it's today or earlier, list as new everyone with `stage: found`, also from earlier runs, and everyone else as due. If it's still to come, list them as later, with the day. The person may move someone up.
6. Leave out everyone with `stage: no contact` or `stage: not a fit`, or whose `next` is empty, and say who that is.
7. Update the listing.

## Writes

- `01-find/this-week.md`: who is new, who is due, who comes later, and whose message waits to be sent, each with a link to their note.
- A new note for each new lead, and the listing, in [clients](../../clients/).

## Gate

- Checker: person
- Every name on the person's list is in this week's file, or it says why not.
- Nobody who wants no messages is listed as new or due.
- Nobody was added from a website.

## Write scope

- [Clients](../../clients/)
