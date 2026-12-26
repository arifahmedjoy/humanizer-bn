"""Build the unseen test set: fresh English texts, translated to Bangla by the plain model."""
import json
from run import claude, block

DRAFTS = """Write 48 short original English texts, 1 to 3 sentences each, 6 for each category:
support (reply to a customer), email (workplace), social (social media post), blog (article paragraph),
ui (app screen, button, error), kb (how-to step for web hosting), notice (school, office or building),
product (online shop description). Vary tone. Use numbers and conditions in some. No real people or brands.
Return only a JSON array of {"id": "support-1", "en": "..."}."""

items = block(claude(DRAFTS, "claude-opus-5-6")["result"], "[]")
out = claude("Translate each English text into Bangla for readers in Bangladesh. Return only a JSON object "
             "mapping id to the Bangla.\n\n" + json.dumps(items, ensure_ascii=False), "claude-sonnet-5-6")
bn = block(out["result"], "{}")
for x in items:
    x["bn"] = bn[x["id"]]
json.dump(items, open("set.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items")
for x in items[::12]:
    print(x["id"], "|", x["en"], "|", x["bn"])
