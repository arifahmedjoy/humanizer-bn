# Contributing

The most useful thing you can send is a line that sounds wrong to you as a Bangla reader. You do not
need to write code. বাংলায় লিখলেও চলবে।

After changing `SKILL.md`, run `python tools/build_claude_directory.py`. It rebuilds `claude-directory/`, the copy sent to
the Claude plugin directory. Do the same after changing the manifest, icon or licence. The check on GitHub
fails if you forget. `claude-directory/README.md` is written by hand.

## Where it is published

| Channel | How an update reaches it |
|---|---|
| GitHub, `npx skills`, Codex and Claude Code installs from this repository | On push to `main` |
| Claude plugin directory | Reads `claude-directory/`. New commits are scanned, then the maintainer publishes them |
| Gemini CLI gallery | Picked up from the `gemini-cli-extension` topic and `gemini-extension.json` |
| Cursor marketplace | Submitted, waiting for review |
| OpenAI plugin directory | Not submitted: it was not accepting skill-only plugins on 27 December 2026. `tools/build_openai_zip.py` builds the upload |

A release changes the version in every manifest and in `gemini-extension.json`, adds a CHANGELOG entry and
rebuilds `claude-directory/`.

## Report a line

Open an issue with the "Unnatural or wrong line" form. Give the text before, what the skill returned,
how you would say it, and where you would say it (chat, shop page, legal document). Remove names,
phone numbers, addresses and anything private first.

## Change a rule

1. Fork, and make a branch from `main`.
2. Edit `skills/humanizer-bn/SKILL.md`. Show the change with an example: the weak line and the better one.
3. Say who the rule helps and when it should not apply. A rule that rewrites good Bangla is worse than no rule.
4. If you touch `check_bn.py`, add a test and run `python -m unittest discover -s tests`.
5. Open a pull request. Keep it to one change.

Explain regional or register choices. This skill targets Bangladeshi চলিত, with সাধু for legal
documents. Other varieties are welcome as a proposal in an issue first.

## Test a change to the skill

This needs Claude Code and costs real usage.

```sh
cd evals
python run.py      # skips calls already recorded; move results/ aside for a fresh run
python judge.py
python score.py
```

Do not tune a rule on the test texts and then report the score on the same texts. Add new texts, or say
plainly that the rule was written from them.

## Licence

By contributing you agree that your work is released under the MIT licence of this repository. Only send
text you wrote yourself or may share under that licence.
