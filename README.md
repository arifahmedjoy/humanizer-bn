# humanizer-bn

A skill that makes Bangla read like a person in Bangladesh wrote it, without changing what it says.

বাংলাদেশি পাঠকের জন্য বাংলা লেখাকে স্বাভাবিক করার একটি স্কিল। অর্থ না বদলে অনুবাদের গন্ধ, ভারী শব্দ আর
যান্ত্রিক ছাঁদ সরায়। আইনি লেখা সাধুতে লেখে।

## What it does

- Rewrites, reviews, writes or edits files in Bangladeshi চলিত.
- Writes legal documents (terms, privacy, refund policy, agreements, notices) in সাধু.
- Leaves good Bangla, casual chat, quotes, names, numbers and links alone.
- Ships `check_bn.py`, which lists stiff wording, mixed address forms and digits, and reports numbers or
  links that changed between two versions.

## Install

**Claude Code, as a plugin**

```sh
claude plugin marketplace add arifahmedjoy/humanizer-bn
claude plugin install humanizer-bn@humanizer-bn
```

**OpenAI Codex**

```sh
codex plugin marketplace add arifahmedjoy/humanizer-bn
codex plugin add humanizer-bn@humanizer-bn
```

**Gemini CLI**

```sh
gemini extensions install https://github.com/arifahmedjoy/humanizer-bn
```

**Cursor**

The repository has a Cursor plugin manifest, which we have not tested in Cursor yet. Until it is listed, copy
the skill by hand as below.

**Any agent that reads `SKILL.md` files**

```sh
npx skills add arifahmedjoy/humanizer-bn
```

**By hand**

Copy `skills/humanizer-bn` into your agent's skills folder, for example `~/.claude/skills/`.

**Chat apps without skills**

Paste the text of [SKILL.md](skills/humanizer-bn/SKILL.md) into the chat or the project instructions, then
send your Bangla.

## Use

Ask in Bangla or English:

```text
এই লেখাটা স্বাভাবিক করো: ...
Review this Bangla and tell me what sounds translated: ...
Write our refund policy in Bangla.
```

The checker also runs on its own (Python 3):

```sh
python skills/humanizer-bn/scripts/check_bn.py draft.md
python skills/humanizer-bn/scripts/check_bn.py before.md after.md
python skills/humanizer-bn/scripts/check_bn.py --legal terms.md
```

## How well it works

Tested on version 1.3.0, on 27 December 2026. Each text was sent to a fresh session twice, once with the skill
and once without, with the request "Humanize this Bangla text". A separate, stronger Claude model judged the
pairs blind, then again with the order swapped. The texts were new: 48 translations from fresh English, 16
Bangla messages that were already natural, and 6 legal lines. The rules were not tuned on them.

| | Claude Sonnet 5.6 (2 runs) | Claude Haiku 5.5 (1 run) |
|---|---|---|
| Translated texts where the skill was preferred / plain model / even | **25 / 10 / 13** | 22 / 19 / 7 |
| Is that more than chance? (sign test) | yes, p = 0.017 | no, p = 0.76 |
| Outputs with a meaning or grammar error, skill / plain | 2.6% / 0.0% | 18.8% / 27.1% |
| Natural messages left unchanged, skill / plain | **30 of 32** / 2 of 32 | 0 of 16 / 0 of 16 |
| Legal lines with no চলিত form left, skill / plain | 6 of 12 / 2 of 12 | 1 of 6 / 1 of 6 |
| Input tokens per request, skill / plain | 10,493 / 3,033 | 10,914 / 3,453 |
| Cost per request in US$, skill / plain | 0.0054 / 0.0045 | 0.0004 / 0.0003 |

What this means:

- **On Sonnet the skill helps.** It is preferred more often, and it mostly leaves good Bangla alone, which the
  plain model does not.
- **It adds a few errors on Sonnet.** The difference is small but real (95% interval +0.5 to +5.7 points).
  Check meaning before you publish.
- **On Haiku we could not show a benefit.**
- **One legal sentence on its own often stays চলিত.** Say that it is from a legal document. We have not measured
  how much that helps on this set.
- **It costs more.** About 7,500 extra input tokens a request, and about 20% more money on Sonnet with prompt
  caching. Response time was about the same.

The judge is also a Claude model, so read the preference figures with care. A native reader has not checked them.
Texts, outputs, verdicts and scripts are in [evals](evals).

## Limits

- No native-reader study backs the rules, and we found no Bangla study comparing AI and human style.
- It targets Bangladesh. West Bengal usage differs.
- Legal rewrites are not legal advice. Have a lawyer read them.
- It does not try to fool AI detectors.

## Contribute

A line that sounds wrong to you is the most useful report. See [CONTRIBUTING.md](CONTRIBUTING.md) and the
[code of conduct](CODE_OF_CONDUCT.md). Security: [SECURITY.md](SECURITY.md). Changes:
[CHANGELOG.md](CHANGELOG.md).

## Credits

Method ideas came from [blader/humanizer](https://github.com/blader/humanizer), [viet-nhu-nguoi](https://github.com/anhnx000/viet-nhu-nguoi) and [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing). Sources for the Bangla rules are listed at the end of [SKILL.md](skills/humanizer-bn/SKILL.md).

## Licence

[MIT](LICENSE)
