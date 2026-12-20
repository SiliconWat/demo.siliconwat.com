#!/usr/bin/env python3
"""Cut the passages the chat screens show (build-chat.py) out of the released text, and write chat-passages.json.

    python3 pick-chat.py

Read through the server these screens belong to (github.com/SiliconWat/khmer-tipitaka-mcp, a sibling folder), so the counts here are
the counts it gives, and the release is checked against its pin first. Every mark is an exact slice of the typed page (the typed text
holds zero-width spaces, so a retyped highlight would not match). ⛔ A mark sits only where a tool located words: nothing here lines up
the Pāli with the Khmer, so a search of one leaf marks nothing on the other.
"""
import collections, io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MCP = os.path.join(HERE, "..", "..", "khmer-tipitaka-mcp")
os.environ.setdefault("KHMER_TIPITAKA_DATA", os.path.join(HERE, "..", "..", "tipitaka-khmer/data/release/khmer-tipitaka-transcription/data"))
sys.path.insert(0, MCP)
from khmer_tipitaka_mcp import server as S  # noqa: E402

TERM, NONE = "ប្រកបដោយមេត្តា", "ទូរសព្ទដៃ"           # "with loving-kindness"; "mobile phone", in no page
QUOTE = "កុំប្រកាន់ ដោយគ្រាន់តែឮតាមគ្នា"                # AN 3, to the Kālāmas: "do not hold to it only because you heard it"
ANGER = "ឈ្នះបុគ្គលអ្នកក្រោធ ដោយសេចក្ដីមិនក្រោធ"          # Jātaka 151: "overcome the angry one by not being angry"
Z = "[\u200b\u200c\u200d\ufeff]*"
rx = lambda s, sp="": re.compile((Z + (sp + Z if sp else "")).join(re.escape(c) for c in s if not c.isspace()))
assert S.t_control({}).startswith("OK"), S.t_control({})
pages = S.load()


def spans(text, r): return [[m.start(), m.end()] for m in r.finditer(text)]


def page(v, p):
    out = {"volume": v, "page": p, "basket": S.basket(v)}
    for leaf in ("khmer", "pali"):
        r = pages.get((v, p, leaf))
        if r: out[leaf], out["printed"] = r["text"], S.printed(r)
    return out


hits, n, per, vols = [], 0, collections.Counter(), set()
for k in S._order:
    sp = spans(pages[k]["text"], rx(TERM))
    if not sp: continue
    n += len(sp); per[S.basket(k[0])] += 1; vols.add(k[0])
    t, (a, b) = pages[k]["text"], sp[0]
    # the phrase around the words: Khmer is spaced by phrase, so cut at spaces, never inside a word
    l, e = a, b
    for _ in range(2): l = max(t.rfind(" ", 0, max(l - 1, 0)), t.rfind("\n", 0, max(l - 1, 0))) + 1
    while e < len(t) and (t[e] not in " \n" or e - b < 34) and t[e] != "\n": e += 1
    while t[l] in "។ \u200b" and l < a: l += 1           # a phrase never opens on the stop that closed the last one
    hits.append({"volume": k[0], "page": k[1], "leaf": k[2], "basket": S.basket(k[0]), "printed": S.printed(pages[k]), "times": len(sp),
                 "line": t[l:e], "marks": [[x - l, y - l] for x, y in sp if x >= l and y <= e], "cut": [l > 0 and t[l - 1] != "\n", e < len(t) and t[e] != "\n"]})
told = int(S.t_search({"term": TERM}).split(" ")[0])
assert told == n, "the server counts %d, this counts %d" % (told, n)
assert S.t_search({"term": NONE}).startswith("0 matches")

shown = {"mind": page(15, 274), "kalama": page(41, 218), "king": page(58, 68)}
shown["mind"]["marks"] = {"khmer": spans(shown["mind"]["khmer"], rx(TERM))}
shown["kalama"]["marks"] = {"khmer": spans(shown["kalama"]["khmer"], rx(QUOTE, r"\s*"))}
shown["king"]["marks"] = {"khmer": spans(shown["king"]["khmer"], rx(ANGER, r"\s*"))}
assert len(shown["king"]["marks"]["khmer"]) == 1
assert len(shown["mind"]["marks"]["khmer"]) == 2 and len(shown["kalama"]["marks"]["khmer"]) == 1
assert S.t_verify({"cite": "K41:218", "quote": QUOTE}).startswith("VERIFIED"), S.t_verify({"cite": "K41:218", "quote": QUOTE})
assert "pali" not in shown["king"]
first = lambda b, k: [h for h in hits if b is None or h["basket"] == b][:k]
out = {"commit": S.PIN["commit"], "term": TERM, "none": NONE, "quote": QUOTE, "anger": ANGER, "matches": n, "pages": len(hits), "volumes": len(vols), "per": per,
       "typed": len(pages), "all": first(None, 3), "sutta": first("sutta", 8), "shown": shown}
io.open(os.path.join(HERE, "chat-passages.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
print("%d matches · %d pages · %d volumes · %s · release %s" % (n, len(hits), len(vols), dict(per), S.PIN["commit"][:7]))
tags = collections.Counter(t for r in pages.values() for t in re.findall(r"</?[a-zA-Z][^>]{0,30}>", r["text"]))
print("markup inside the typed text:", tags.most_common(12))
