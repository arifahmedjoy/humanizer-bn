"""Blind judge. Every with/without pair on the English-sourced set is judged twice, order swapped."""
import json, random, os
from concurrent.futures import ThreadPoolExecutor
from run import claude, block

PROMPT = """You are judging Bangla for readers in Bangladesh. Each row has the English source and two Bangla
versions, A and B. For each row give: "better": "A", "B" or "tie" (which reads more like a Bangladeshi
person wrote it, with the same meaning); "errA" and "errB": true only if that version changes the meaning
of the English or has a grammar mistake. Return only a JSON array of
{"n": 1, "better": "A", "errA": false, "errB": false}."""

src = {x["id"]: x["en"] for x in json.load(open("set.json", encoding="utf-8"))}
out = {}
for line in open("results/runs.jsonl", encoding="utf-8"):
    r = json.loads(line)
    if r["id"] in src:
        out[(r["model"], r["run"], r["id"], r["arm"])] = r["out"]
pairs = sorted({k[:3] for k in out})
rng = random.Random(7)
rng.shuffle(pairs)
first = {p: rng.choice(["with", "without"]) for p in pairs}

def batch(job):
    start, swap = job
    rows, keys = [], []
    for n, p in enumerate(pairs[start:start + 24], 1):
        a = first[p] if not swap else ("without" if first[p] == "with" else "with")
        b = "without" if a == "with" else "with"
        rows.append({"n": n, "english": src[p[2]], "A": out[p + (a,)], "B": out[p + (b,)]})
        keys.append((p, a, b))
    for attempt in range(3):
        try:
            v = block(claude(PROMPT + "\n\n" + json.dumps(rows, ensure_ascii=False), "claude-opus-5-6")["result"], "[]")
            assert len(v) == len(rows)
            break
        except Exception as e:
            print("retry", job, e, flush=True)
    else:
        raise SystemExit("judge failed")
    res = []
    for row, (p, a, b) in zip(sorted(v, key=lambda x: x["n"]), keys):
        res.append({"model": p[0], "run": p[1], "id": p[2], "pass": int(swap),
                    "better": {"A": a, "B": b}.get(row["better"], "tie"),
                    "err_" + a: bool(row["errA"]), "err_" + b: bool(row["errB"])})
    return res

jobs = [(s, w) for s in range(0, len(pairs), 24) for w in (False, True)]
with open("results/judged.jsonl", "w", encoding="utf-8") as f:
    for res in ThreadPoolExecutor(6).map(batch, jobs):
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in res)
print(len(pairs), "pairs judged twice")
