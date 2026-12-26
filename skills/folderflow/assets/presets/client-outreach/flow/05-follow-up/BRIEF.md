# Follow up

## Reads

- `04-review/decisions.md`: which messages were approved.
- [Rules for messages](../../kit/rules.md): when to follow up.
- [Clients](../../clients/): only the notes of the people in this run.

## Does

1. Ask the person which messages they really sent, and who has answered.
2. In each of those notes, add a line under "What happened". Set the stage, `last-contact`, `next` and the next step.
3. Was it a follow-up? Count it in the note. If the rules allow no more, leave `next` empty and say so in the next step.
4. Approved, but not sent yet? Set `stage: approved`, set `next` to the day they want to send it, and link the message from the next step.
5. If someone doesn't want to hear from us, set `stage: no contact` and leave `next` empty.
6. Update the listing.

## Writes

- `05-follow-up/sent.md`: what was sent, when, and what's next for each person.
- The new fields in each note, and the listing, in [clients](../../clients/).

## Gate

- Checker: person
- Only what the person said they sent is marked as sent.
- Everyone in this run has a next date, or a note that says why not.

## Write scope

- [Clients](../../clients/)
