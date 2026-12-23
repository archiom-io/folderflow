---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Your first contribution

One small change, from start to finish. We'll make an unclear sentence clearer. It's the easiest way to learn the path, and it really helps.

You need a free GitHub account. Then pick a way:

| | Good for | You need |
|---|---|---|
| [In your browser](#in-your-browser) | A small change to one page | Nothing else |
| [On your computer](#on-your-computer) | Anything bigger | [git](https://git-scm.com/downloads) |

## Find something small

Read any page in the [documentation](../README.md) until a sentence makes you stop. That's your change. Or pick an issue marked [good first issue](https://github.com/archiom-io/folderflow/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).

## In your browser

1. Open the page on GitHub, and select the pencil above the text.
2. GitHub offers you a fork, which is your own copy of the project. Select **Fork this repository**.
3. Change the sentence. **Preview** shows how it will look.
4. Select **Commit changes…**
5. In the first box, write a title in our format, such as `docs: explain what a gate is`.
6. In the bigger box, say why. End with your sign-off, on a line of its own:

   ```text
   Signed-off-by: Your Name <you@example.com>
   ```

   It certifies that you may submit this change, and it stays public. [What it means, and how to keep your email private](../engineering/git-workflow.md#sign-off).
7. Select **Propose changes**, then **Create pull request**.
8. Fill in the form, and select **Create pull request** once more.

That's it. Skip to [what happens next](#what-happens-next).

## On your computer

1. **Fork the project.** On [its page](https://github.com/archiom-io/folderflow), select **Fork** at the top right, then **Create fork**.
2. **Copy your fork to your computer.** Put your GitHub name in place of `YOUR-NAME`:

   ```bash
   git clone https://github.com/YOUR-NAME/folderflow.git
   ```

   ```bash
   cd folderflow
   ```

3. **Start a branch.** Name it after the work:

   ```bash
   git switch -c docs/explain-gates
   ```

4. **Make the change** in any editor. If you use an AI agent, read [contributing with an AI agent](ai-agents.md) first.
5. **Read it through:**

   ```bash
   git diff
   ```

6. **Commit it.** The `-s` adds your [sign-off](../engineering/git-workflow.md#sign-off):

   ```bash
   git commit -a -s -m "docs: explain what a gate is"
   ```

   Did you create a new file? Run `git add` with its name first.
7. **Send it to your fork:**

   ```bash
   git push -u origin docs/explain-gates
   ```

8. **Open the pull request.** Go back to [the project's page](https://github.com/archiom-io/folderflow), select **Compare & pull request**, and fill in the form.

## What happens next

- **Automatic checks start.** They run the tests, and check your title and your sign-off. On your first pull request, they wait until a maintainer starts them [[GitHub approving runs]](../research/citations.md#github-approving-runs).
- **A maintainer reads it**, usually within a week or so.
- **They may ask for changes.** Make them on the same branch, commit and push again. The pull request updates itself.
- **They merge it.** Your change is now one commit on `main`, with your name on it.
- **You tidy up.** Delete the branch, and select **Sync fork** on your fork's page before you start the next one.

## When something goes wrong

| What happened | What to do |
|---|---|
| You forgot the sign-off | On your computer: `git rebase --signoff main`, then `git push --force-with-lease`. In the browser: add the line as a comment on your pull request, and a maintainer puts it into the merged commit. The check stays red, and that's fine |
| Another check is red | Select it to read what went wrong. If the message doesn't help you, ask in the pull request |
| Git asks who you are | It wants a name and an email for your commits, and shows the two commands to run |
| You committed on `main` | Run `git switch -c docs/my-change`. Your commit comes along |
| GitHub reports a conflict | Someone changed the same lines. Say so in the pull request if you'd like help |
| You're stuck | Ask in the pull request. An unfinished one is fine: open it as a draft |

Ready for something bigger? Read the [feature lifecycle](feature-lifecycle.md).
