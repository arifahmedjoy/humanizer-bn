"""Scan Bangla text for review candidates, or compare a rewrite with its original.
  python check_bn.py text.md [more.md ...]     (several files: consistency is checked across them)
  python check_bn.py rewrite.md --original original.md
  python check_bn.py terms.md --legal        (legal text is সাধু: list চলিত forms instead)
Hits are places to reread, not proof of AI writing. Exit 1 only when facts differ."""
import argparse, collections, re, sys, unicodedata

def nfc(s): return unicodedata.normalize("NFC", s)
def read(p): return nfc(open(p, encoding="utf-8-sig").read())

WORD = re.compile(r"[\u0980-\u09e5\u09f0-\u09ff\u200c\u200d]+")
# Stems match the start of a word, so suffixed forms count too.
GROUPS = {
 "সাধু form": "করিয়া করিতে করিবে করিল হইবে হইয়া হইতে হইল তাহার তাহাদের যাহা ইহা উহা",
 "book connector": "এছাড়া অতএব ফলস্বরূপ সুতরাং উপরন্তু পরিশেষে সামগ্রিকভাবে উল্লেখ্য",
 "inflation": "যুগান্তকারী বিপ্লবী অত্যাধুনিক অপরিসীম অনস্বীকার্য নিরবচ্ছিন্ন দিগন্ত",
 "heavy verb": "প্রদান সম্পন্ন সম্পাদন",
 "passive or official": "দ্বারা কর্তৃক",
}
PHRASES = {
 "passive or official": ["হয়ে থাকে"],
 "staged opener": ["কখনো ভেবে দেখেছেন", "চলুন জেনে নেওয়া", "নিয়ে চিন্তিত"],
 "chatbot leftover": ["আশা করি এটি সহায়ক", "চমৎকার প্রশ্ন", "আরও জানতে চাইলে"],
 "not-only frame": ["শুধুমাত্র", "ই নয়,"],
 "dash": ["—", " – "],
}
# Whole words only; forms that are also valid সাধু (করে, দিতে, করা) are left out.
CHOLITO = ("করব করবে করবেন করছি করছে করছেন করলে করলেন করতে করেছি করেছে করেছেন করেনি হবে হবেন হলে হতে হলো "
           "হচ্ছে হয়েছে হয়ে যাবে যাবেন যাচ্ছে পাব পাবে পাবেন পারব পারবে পারবেন দেব দেবে দেবেন নেব নেবে নেবেন "
           "থেকে সাথে ছাড়া দিয়ে নিয়ে পাঠিয়ে তার তাদের তাকে এটা এটি ওটা সেটা সেটি যেটা নেই নয় তাহলে পুরো ওই বাইরে বাইরের দেখার পাঠানোর মিলিয়ে")
LEGAL_OK = {"সাধু form", "heavy verb", "passive or official"}
VARIANTS = [["অগ্রিম","অ্যাডভান্স"],["পেজ","পাতা"],["সাপ্লায়ার","সরবরাহকারী"],["ট্রানজেকশন","ট্রানজ্যাকশন"],
            ["সাথে","সঙ্গে"],["হলো","হল"],["ওয়েবসাইট","ওয়েব সাইট"]]
ADDRESS = {"আপনি": {"আপনি","আপনার","আপনাকে","আপনারা"}, "তুমি": {"তুমি","তোমার","তোমাকে","তোমরা"},
           "তুই": {"তুই","তোর","তোকে","তোরা"}}
HEDGES = "না নেই নয় শুধু হয়তো সম্ভবত প্রায় সাধারণত সর্বোচ্চ কমপক্ষে পারে পারেন এখনো".split()
SUFFIXES = [nfc(x) for x in ["", "র", "ের", "এ", "ে", "য়", "তে", "কে", "টি", "টা", "টির", "টার", "গুলো"]]
DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
LITERAL = re.compile(r"https?://[^\s<>)\"'।]+|[\w.+-]+@[\w-]+\.[\w.]+|`[^`\n]+`")
NUMBER = re.compile(r"\d+(?:[.,:]\d+)*")

def scan(text, legal=False):
    hits, words = [], []
    for n, line in enumerate(text.splitlines(), 1):
        w = WORD.findall(line); words += w
        if legal:
            hits += [("চলিত form in legal text", n, x) for x in w if x in nfc(CHOLITO).split()]
        for name, stems in GROUPS.items():
            if legal and name in LEGAL_OK: continue
            for s in nfc(stems).split():
                hits += [(name, n, x) for x in w if x.startswith(s)]
        for name, ps in PHRASES.items():
            hits += [(name, n, p.strip()) for p in map(nfc, ps) if p in line]
    count = collections.Counter(words)
    notes = []
    for pair in VARIANTS:
        used = [v for v in map(nfc, pair)
                if (v in text if " " in v else any(v + x in count for x in (SUFFIXES if len(v) > 3 or v == nfc("পেজ") else [""])))]
        if len(used) > 1: notes.append("mixed words: " + " / ".join(used))
    forms = [k for k, v in ADDRESS.items() if count.keys() & {nfc(x) for x in v}]
    if len(forms) > 1: notes.append("mixed address: " + " / ".join(forms))
    if re.search("[০-৯]", text) and re.search(r"(?<![A-Za-z\d-])\d", LITERAL.sub(" ", text)):
        notes.append("mixed digits: Bangla and Latin")
    return hits, notes

def facts(text):
    lit = LITERAL.findall(text)
    rest = LITERAL.sub(" ", text).translate(DIGITS)
    return collections.Counter(lit), collections.Counter(x.replace(",", "") for x in NUMBER.findall(rest))

def compare(old, new):
    bad, warn = [], []
    for label, a, b in zip(("link, address or code", "number"), facts(old), facts(new)):
        for x in sorted(set(a) - set(b)): bad.append(f"{label} lost: {x}")
        for x in sorted(set(b) - set(a)): bad.append(f"{label} added: {x}")
    a, b = (collections.Counter(WORD.findall(t)) for t in (old, new))
    for h in map(nfc, HEDGES):
        if a[h] != b[h]: warn.append(f"check meaning: '{h}' {a[h]} -> {b[h]}")
    return bad, warn

if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+"); ap.add_argument("--original")
    ap.add_argument("--legal", action="store_true")
    a = ap.parse_args()
    if a.original and len(a.files) > 1: ap.error("--original takes one rewrite file")
    texts = [read(f) for f in a.files]
    text = "\n".join(texts)
    total = 0
    for f, t in zip(a.files, texts):
        for name, n, x in scan(t, a.legal)[0]:
            total += 1
            print(f"{f + ' ' if len(a.files) > 1 else ''}line {n}: {name}: {x}")
    notes = scan(text)[1]
    for x in notes: print(x)
    print(f"{total} candidates, {len(notes)} consistency notes")
    bad = []
    if a.original:
        bad, warn = compare(read(a.original), text)
        for x in bad + warn: print(x)
        print("facts differ" if bad else "numbers and literals match")
    sys.exit(1 if bad else 0)
