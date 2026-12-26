"""Turn results/*.jsonl into results/summary.md."""
import json, os, random, re, sys, collections
from math import comb
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "humanizer-bn", "scripts"))
import check_bn

runs = [json.loads(l) for l in open("results/runs.jsonl", encoding="utf-8")]
judged = [json.loads(l) for l in open("results/judged.jsonl", encoding="utf-8")]
MODELS = list(dict.fromkeys(r["model"] for r in runs))
rng = random.Random(1)
mean = lambda v: sum(v) / len(v)
flat = lambda t: re.sub(r"[\s।,.!?;:\"'“”‘’-]+", "", check_bn.nfc(t))

def sign_test(w, l):
    n = w + l
    return 1.0 if not n else min(1.0, 2 * sum(comb(n, k) for k in range(min(w, l) + 1)) / 2 ** n)

def boot(diffs):
    s = sorted(mean(rng.choices(diffs, k=len(diffs))) for _ in range(10000))
    return s[250], s[9749]

src = {x["id"]: x["bn"] for x in json.load(open("set.json", encoding="utf-8"))}
for kind, file in (("control", "controls.json"), ("legal", "legal.json")):
    src.update({f"{kind}-{i + 1}": t for i, t in enumerate(json.load(open(file, encoding="utf-8")))})

lines = ["# Test results", ""]
for m in MODELS:
    J = [x for x in judged if x["model"] == m]
    score, err = collections.defaultdict(int), {a: collections.defaultdict(list) for a in ("with", "without")}
    for x in J:
        score[x["id"]] += {"with": 1, "without": -1}.get(x["better"], 0)
        for a in err:
            err[a][x["id"]].append(x["err_" + a])
    w, l = sum(v > 0 for v in score.values()), sum(v < 0 for v in score.values())
    by_pair = collections.defaultdict(list)
    for x in J:
        by_pair[(x["run"], x["id"])].append(x["better"])
    agree = mean([v[0] == v[1] for v in by_pair.values()])
    ids = sorted(score)
    diff = [mean(err["with"][i]) - mean(err["without"][i]) for i in ids]
    lo, hi = boot(diff)
    lines += [f"## {m}", "",
              f"- Preference over {len(ids)} texts: skill better on {w}, plain model better on {l}, even on {len(ids) - w - l}; sign test p = {sign_test(w, l):.3f}.",
              f"- Judge verdicts: skill {sum(x['better'] == 'with' for x in J)}, plain {sum(x['better'] == 'without' for x in J)}, tie {sum(x['better'] == 'tie' for x in J)}; same verdict after swapping order {agree:.0%}.",
              f"- Outputs flagged for a meaning or grammar error: skill {mean([mean(err['with'][i]) for i in ids]):.1%}, plain {mean([mean(err['without'][i]) for i in ids]):.1%}; difference 95% interval {lo:+.1%} to {hi:+.1%}."]
    R = [r for r in runs if r["model"] == m]
    for label, prefix in (("Natural texts left exactly as written", "control"),):
        for a in ("with", "without"):
            c = [r for r in R if r["arm"] == a and r["id"].startswith(prefix)]
            lines.append(f"- {label}, {a} skill: {sum(r['out'] == src[r['id']] for r in c)}/{len(c)} (ignoring punctuation and spacing: {sum(flat(r['out']) == flat(src[r['id']]) for r in c)}/{len(c)}).")
    for a in ("with", "without"):
        c = [r for r in R if r["arm"] == a and r["id"].startswith("legal")]
        left = sum(any(h[0].startswith("চলিত") for h in check_bn.scan(check_bn.nfc(r["out"]), True)[0]) for r in c)
        lines.append(f"- Legal lines with no চলিত form left, {a} skill: {len(c) - left}/{len(c)}.")
    for a in ("with", "without"):
        c = [r for r in R if r["arm"] == a]
        lines.append(f"- Cost per request, {a} skill: {mean([r['input_tokens'] for r in c]):,.0f} input tokens, {mean([r['output_tokens'] for r in c]):,.0f} output, US${mean([r['cost_usd'] for r in c]):.4f}, {mean([r['ms'] for r in c]) / 1000:.1f} s.")
    lines.append("")
open("results/summary.md", "w", encoding="utf-8").write("\n".join(lines))
sys.stdout.reconfigure(encoding="utf-8")
print("\n".join(lines))
