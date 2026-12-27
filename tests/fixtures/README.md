# Fixtures

Small example folders that several tests share. A test that needs only a few files writes them itself.

| Folder | What it's for |
|---|---|
| [`links`](links/README.md) | A small workspace with every kind of link the link checker understands. All of them work |
| [`sources`](sources/README.md) | A small workspace with quotes in seven languages and a caption file. All of them pass |
| [`unicode`](unicode/README.md) | File names, headings and links in Chinese, Japanese, Korean, Thai, Spanish and German |

If you add one, list it here. Every link in a fixture has to work, because the link checker also runs on this whole repository. A test that needs a broken link writes it itself.

Everything in a fixture is written for this project and made up: no real names, messages or files. The rules are in the [testing standard](../../docs/engineering/testing-standard.md#where-things-go).
