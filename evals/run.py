"""Run every text with and without the skill. Each call is a fresh `claude -p` session with no tools.
Usage, from this folder:  python make_set.py && python run.py && python judge.py && python score.py"""
import json, os, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "skills", "humanizer-bn", "SKILL.md")
PROMPT = "Humanize this Bangla text. Return only the Bangla.\n\n"
ARMS = {"sonnet": ("claude-sonnet-5-6", 2), "haiku": ("claude-haiku-5-5", 1)}   # model, runs

def block(text, kind):
    return json.loads(text[text.index(kind[0]):text.rindex(kind[1]) + 1])

def claude(prompt, model, system_file=None):
    cmd = [shutil.which("claude"), "-p", "--safe-mode", "--tools", "", "--no-session-persistence",
           "--output-format", "json", "--model", model]
    if system_file:
        cmd += ["--append-system-prompt-file", system_file]
    with tempfile.TemporaryDirectory() as empty:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                           cwd=empty, timeout=900)
    assert r.returncode == 0, (r.stderr or r.stdout)[:300]
    return json.loads(r.stdout)

def main():
    body = open(SKILL, encoding="utf-8").read().split("---", 2)[2]
    system = os.path.join(tempfile.gettempdir(), "humanizer_bn_eval.md")
    open(system, "w", encoding="utf-8").write("Follow this writing skill for the user's request.\n" + body)
    items = {x["id"]: x["bn"] for x in json.load(open("set.json", encoding="utf-8"))}
    for kind in ("control", "legal"):
        for i, t in enumerate(json.load(open("controls.json" if kind == "control" else "legal.json", encoding="utf-8"))):
            items[f"{kind}-{i + 1}"] = t
    path = "results/runs.jsonl"
    done = set()
    if os.path.exists(path):
        done = {tuple(json.loads(l)[k] for k in ("id", "model", "arm", "run")) for l in open(path, encoding="utf-8")}
    jobs = [(i, m, a, n) for m, (_, runs) in ARMS.items() for n in range(runs)
            for i in items for a in ("with", "without") if (i, m, a, n) not in done]
    print(len(jobs), "calls", flush=True)

    def go(job):
        i, m, arm, n = job
        try:
            d = claude(PROMPT + items[i], ARMS[m][0], system if arm == "with" else None)
        except Exception as e:
            return {"error": f"{job}: {e}"}
        u = d["usage"]
        return {"id": i, "model": m, "arm": arm, "run": n, "out": d["result"].strip(),
                "input_tokens": u["input_tokens"] + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0),
                "output_tokens": u["output_tokens"], "cost_usd": d["total_cost_usd"], "ms": d["duration_ms"]}

    with open(path, "a", encoding="utf-8") as f:
        for row in ThreadPoolExecutor(8).map(go, jobs):
            if "error" in row:
                print(row["error"], flush=True)
            else:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
    print(sum(1 for _ in open(path, encoding="utf-8")), "rows")

if __name__ == "__main__":
    main()
