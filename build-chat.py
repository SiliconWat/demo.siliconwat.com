#!/usr/bin/env python3
"""Generate the chat screens' artboards (MA roadmap A832, milestone 1) and write them into canvas.json as the page "chat".

    python3 pick-chat.py && python3 build-chat.py && python3 measure.py && python3 build-chat.py

Two screens an AI assistant can show inside its chat, for the Khmer Tipiṭaka server at mcp.siliconwat.com: RESULTS (a search) and
A PAGE (a tap on a result, or a quote checked). One file in two places: the same file is a web page for people with no assistant.
The C-names are these boards' own; S1–S8 belong to the finder (build-boards.py).

⛔ On the screen: the typed text and our own labels, nothing a model wrote. The assistant around it is drawn as gray lines, and no
   assistant is named. The people's messages are made up; every count is the server's own answer on the pinned release.
⛔ A mark sits only on words a tool located (pick-chat.py). The Pāli and the Khmer are never lined up for the reader.
Results keep the edition's order (volume, then page): no "best match".
Left out INSIDE the chat, on purpose: the share button and the theme switch (the assistant's app has both jobs) and any visit count
(the server records nothing). The web page carries the first two, and counts no visits either: its address names the page being read.
"""
import hashlib, html, io, json, os, re
import importlib.util
from brand import fill, icon_svg

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("boards", os.path.join(HERE, "build-boards.py")); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
D = json.load(io.open(os.path.join(HERE, "chat-passages.json"), encoding="utf-8"))
MIND, KALAMA, KING = (D["shown"][k] for k in ("mind", "kalama", "king"))
PAGE, W, H, DW, DH = "chat", 390, 844, 1280, 800
esc, km_num = html.escape, B.km_num
NEXT = B.ic('<path d="m9 5 7 7-7 7"/>', 18)
TICK = B.ic('<path d="m5 12.5 4.5 4.5L19 7.5"/>', 18)
CLOSE = B.ic('<path d="M6 6l12 12M18 6 6 18"/>', 20)
MENU = B.ic('<path d="M4 7h16M4 12h16M4 17h16"/>', 20)
WIDE = B.ic('<path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/>')
LIST = B.ic('<path d="M4 6h16M4 12h16M4 18h10"/>')
num = lambda t, n: t(format(n, ","), km_num(n))


# ── parts ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def top(t):
    km = t("", "1")
    langs = '<span class="seg"><span%s>EN</span><span%s>ខ្មែរ</span></span>' % (("", ' class="on"') if km else (' class="on"', ""))
    return ('<div class="top"><div class="id">%s<div><b>%s</b><span>%s</span></div></div>%s</div>'
            % (icon_svg("var(--accent)", 24), t("The Khmer Tipiṭaka", "ព្រះត្រៃបិដកខ្មែរ"), t("As typed from the printed edition", "ដូចដែលបានវាយចេញពីច្បាប់បោះពុម្ព"), langs))


def place(t, p):
    return t("%s · Volume %d · page %d" % (B.BASKET[p["basket"]][0], p["volume"], p["printed"]),
             "%s · ភាគ %s · ទំព័រ %s" % (B.BASKET[p["basket"]][1], km_num(p["volume"]), km_num(p["printed"])))


def ref(p): return "K%d:%d" % (p["volume"], p["page"])


def switch(t, on): return '<span class="seg lf"><span%s>%s</span><span%s>%s</span></span>' % (
    ' class="on"' if on == "khmer" else "", t("Khmer", "ខ្មែរ"), ' class="on"' if on == "pali" else "", t("Pāli", "បាលី"))


def where(t, p, leaf="khmer", sw=True):
    both = "pali" in p
    return ('<div class="where"><b>%s</b><div><span class="c">%s</span>%s</div></div>' % (place(t, p), ref(p), switch(t, leaf) if both and sw else "")
            + ("" if both else '<p class="only">%s</p>' % t("Only the Khmer of this page is typed so far.", "ទំព័រនេះ មានតែភាសាខ្មែរប៉ុណ្ណោះ ដែលបានវាយរហូតមកដល់ពេលនេះ។")))


def text(p, leaf, start=None, stop=None):
    """One leaf as typed: (its running header, its words with the marks, its footnotes). start/stop cut a shorter view at a space."""
    raw = p[leaf]; ms = p["marks"].get(leaf, [])
    lines = raw.split("\n"); i = next(i for i, l in enumerate(lines) if l.strip()); j = next(k for k in range(i + 1, len(lines)) if lines[k].strip())
    at = sum(len(l) + 1 for l in lines[:j + 1])           # the body starts after the page number and the running header
    m = re.search(r"\n<hr>\n", raw, re.I); end = m.start() if m else len(raw)   # the typist's line above the edition's footnotes
    note = raw[m.end():].strip() if m else ""
    a = at if start is None else raw.rfind(" ", at, start) + 1 or at
    z = end if stop is None else raw.rfind(" ", a, min(end, stop))
    out, c = "", a
    for s, e in ms:
        if s >= a and e <= z: out += esc(raw[c:s]) + "<mark>" + esc(raw[s:e]) + "</mark>"; c = e
    out += esc(raw[c:z])
    return lines[j].strip(), ("… " if a > at else "") + re.sub(r"\n[ \u200b]*\n\s*", '<i class="p"></i>', out.strip("\n")), note


def leaf(t, p, which, title=False, **cut):
    run, words, note = text(p, which, **cut)
    body = '<div class="txt%s" lang="%s">%s</div>' % (" pi" if which == "pali" else "", "pi-Khmr" if which == "pali" else "km", words)
    if cut: body = '<div class="cutpage">%s<div class="fade"></div></div>' % body
    return ('<section class="leaf">%s%s%s%s</section>' % ("<h3>%s</h3>" % (t("Pāli", "បាលី") if which == "pali" else t("Khmer", "ខ្មែរ")) if title else "",
            "" if cut else '<p class="run">%s</p>' % esc(run), body, '<div class="note">%s</div>' % esc(note) if note and not cut else ""))


def credit(t):
    return '<p class="credit">%s</p>' % t("The Buddhist Institute’s edition, Phnom Penh, 1927–69 · typed by Se Mong Ly · free for anyone to use",
                                         "បោះពុម្ពដោយពុទ្ធសាសនបណ្ឌិត្យ ភ្នំពេញ ១៩២៧–១៩៦៩ · វាយដោយ លី ម៉ុង សែ · ឥតគិតថ្លៃសម្រាប់មនុស្សគ្រប់គ្នា")


def copy(t): return '<span class="btn">%s%s</span>' % (B.COPY, t("Copy the citation", "ចម្លងឯកសារយោង"))


def nav(t, p):
    return ('<div class="nav"><span class="btn" aria-label="%s">%s</span><span class="btn">%s%s</span><span class="btn" aria-label="%s">%s</span></div>'
            % (t("The page before", "ទំព័រមុន"), B.BACK, LIST, t("Volume %d · page %d" % (p["volume"], p["printed"]), "ភាគ %s · ទំព័រ %s" % (km_num(p["volume"]), km_num(p["printed"]))),
               t("The next page", "ទំព័របន្ទាប់"), NEXT))


def hit(t, h):
    l, out, c = h["line"], "", 0
    for a, b in h["marks"]: out += esc(l[c:a]) + "<mark>" + esc(l[a:b]) + "</mark>"; c = b
    out += esc(l[c:].rstrip())
    times = " · " + t("%d places" % h["times"], "%s កន្លែង" % km_num(h["times"])) if h["times"] > 1 else ""
    return ('<div class="hit"><div><div class="w">%s%s</div><div class="l" lang="km">%s%s%s</div></div>%s</div>'
            % (place(t, h), times, "… " if h["cut"][0] else "", out, " …" if h["cut"][1] else "", NEXT))


def found(t, on=None):
    names = [(None, t("All", "ទាំងអស់"), D["pages"])] + [(k, t(*B.BASKET[k]), D["per"][k]) for k in ("vinaya", "sutta", "abhidhamma")]
    return ('<p class="q" lang="km">“%s”</p><p class="count">%s</p><div class="chips">%s</div>' % (D["term"],
            t("These exact words are on %d typed pages, in %d volumes." % (D["pages"], D["volumes"]),
              "ពាក្យទាំងនេះ មាននៅលើទំព័រដែលបានវាយ ចំនួន %s ក្នុង %s ភាគ។" % (km_num(D["pages"]), km_num(D["volumes"]))),
            "".join('<span class="chip%s">%s %s</span>' % (" on" if k == on else "", n, num(t, c)) for k, n, c in names)))


# ── the screens ────────────────────────────────────────────────────────────────────────────────────────────────────
def C1(t):   # results, in the chat: two pages, then the rest full screen
    return top(t) + found(t) + "".join(hit(t, h) for h in D["all"][:2]) + '<div class="row"><span class="btn main">%s%s</span></div>' % (
        WIDE, t("See all %d pages" % D["pages"], "មើលទំព័រទាំង %s" % km_num(D["pages"]))) + credit(t)


def C2(t):   # the same results, full screen, one basket chosen
    return top(t) + found(t, "sutta") + "".join(hit(t, h) for h in D["sutta"]) + '<div class="row"><span class="btn">%s</span></div>' % t("Show more", "បង្ហាញបន្ថែម") + credit(t)


def short(t, p, lead="", **cut):
    return (top(t) + lead + where(t, p) + leaf(t, p, "khmer", **cut) + '<div class="row"><span class="btn main">%s%s</span></div><div class="row">%s</div>'
            % (WIDE, t("Read the whole page", "អានទំព័រទាំងមូល"), copy(t)) + credit(t))


def C3(t):   # a page, in the chat: the lines around the marks
    a = MIND["marks"]["khmer"]
    return short(t, MIND, start=a[0][0] - 8, stop=a[1][1] + 70)


def whole(t, p, which="khmer", back=True, sheet=""):
    return ((('<div class="back">%s%s</div>' % (B.BACK, t("Results", "លទ្ធផល"))) if back else "") + where(t, p, which) + leaf(t, p, which)
            + '<p class="cite">%s (%s)</p><div class="row">%s</div>' % (cite(t, p), ref(p), copy(t)) + nav(t, p))


def cite(t, p): return B.cite(t, {"volume": p["volume"], "printed": km_num(p["printed"])})


def C4(t): return top(t) + whole(t, MIND)


def C5(t):   # go to a page
    vols = range(14, 35)
    return ('<div class="dimmed">%s</div><div class="sheet"><h2>%s</h2><span class="seg lf">%s</span><p class="lab">%s</p><div class="vols">%s</div>'
            '<div class="row"><span class="btn">%s</span></div><p class="lab">%s</p><div class="field">%s</div><div class="row"><span class="btn main">%s</span></div></div>'
            % (top(t) + whole(t, MIND), t("Go to a page", "ទៅកាន់ទំព័រ"),
               "".join('<span%s>%s</span>' % (' class="on"' if k == "sutta" else "", t(B.BASKET[k][0], B.BASKET[k][1].replace("បិដក", ""))) for k in ("vinaya", "sutta", "abhidhamma")),
               t("Volume (14 to 77)", "ភាគ (១៤ ដល់ ៧៧)"), "".join('<span%s>%s</span>' % (' class="on"' if v == 15 else "", num(t, v)) for v in vols),
               t("Show volumes 35 to 77", "បង្ហាញភាគ ៣៥ ដល់ ៧៧"), t("The page number printed on the page", "លេខទំព័រដែលបោះពុម្ពនៅលើទំព័រ"), num(t, 274), t("Open the page", "បើកទំព័រ")))


def C6(t):   # a quote checked: the words, where they stand
    a = KALAMA["marks"]["khmer"][0]
    ok = '<div class="ok">%s<span>%s</span></div>' % (TICK, t("These words are on this page.", "ពាក្យទាំងនេះ មាននៅលើទំព័រនេះ។"))
    return short(t, KALAMA, ok, start=a[0] - 30, stop=a[1] + 190)


def C7(t): return top(t) + whole(t, KALAMA, "pali", back=False)          # the facing Pāli, with the edition's own footnote
def C8(t): return short(t, KING, start=KING["marks"]["khmer"][0][0] - 14, stop=KING["marks"]["khmer"][0][1] + 150)


def C9(t):   # no match
    return (top(t) + '<p class="q" lang="km">“%s”</p><p class="count">%s</p><p class="only" style="margin:0">%s</p>' % (D["none"],
            t("These exact words are on no typed page.", "ពាក្យទាំងនេះ មិនមាននៅលើទំព័រដែលបានវាយណាមួយទេ។"),
            t("Other words may find it. Not every page of the edition is typed yet.", "ពាក្យផ្សេងអាចរកឃើញ។ ទំព័រខ្លះនៃការបោះពុម្ពនេះ មិនទាន់បានវាយនៅឡើយទេ។")) + credit(t))


def C10(t): return top(t) + whole(t, MIND, back=False)


def CD1(t):  # on a computer, in the chat: the two leaves side by side
    a = MIND["marks"]["khmer"]
    return (top(t) + where(t, MIND, sw=False) + '<div class="two">%s%s</div>' % (leaf(t, MIND, "pali", True), leaf(t, MIND, "khmer", True))
            + '<div class="tools"><span class="btn">%s%s</span><span class="btn">%s%s</span><span class="btn">%s%s</span>%s</div>' % (
                B.BACK, t("Page 273", ""), t("Page 275", ""), NEXT, LIST, t("Go to a page", ""), copy(t)) + credit(t))


CD2 = lambda t: CD1(t)

ASKED = {"C1": ("Where does the Tipiṭaka speak of a mind filled with loving-kindness?", "តើព្រះត្រៃបិដកនិយាយអំពីចិត្តប្រកបដោយមេត្តា នៅត្រង់ណាខ្លះ?"),
         "C3": ("Open the one in volume 15.", "បើកទំព័រនៅភាគ ១៥។"), "C6": ("Is this really in the Tipiṭaka? “Do not hold to it only because you heard it.”", "តើពាក្យនេះ ពិតជាមាននៅក្នុងព្រះត្រៃបិដកមែនទេ? «កុំប្រកាន់ ដោយគ្រាន់តែឮតាមគ្នា»"),
         "C8": ("Show me where a king overcomes anger without anger.", "បង្ហាញខ្ញុំ កន្លែងដែលស្តេចឈ្នះសេចក្តីក្រោធ ដោយសេចក្តីមិនក្រោធ។"), "C9": ("Find “mobile phone” in the Tipiṭaka.", "ស្វែងរកពាក្យ «ទូរសព្ទដៃ» ក្នុងព្រះត្រៃបិដក។")}
ASKED["CD1"] = ASKED["C3"]
SCREENS = [("C1", "Results, in the chat", C1, "chat"), ("C2", "Results, full screen, one basket", C2, "full"), ("C3", "A page, in the chat", C3, "chat"),
           ("C4", "The whole page, full screen", C4, "full"), ("C5", "Go to a page", C5, "full"), ("C6", "A quote checked, in the chat", C6, "chat"),
           ("C7", "The facing Pāli, with the edition’s footnote", C7, "full"), ("C8", "A page whose Pāli is not typed yet", C8, "chat"),
           ("C9", "Words on no typed page", C9, "chat"), ("C10", "The same screen as a web page", C10, "web")]
EXTRA = [("CD1", "CD1", "A page in the chat, English, computer", CD1, "chat", False, True), ("CD2", "CD2", "The same screen as a web page, English, computer", CD2, "web", False, True),
         ("C1Dark", "C1", "Results, dark, English, phone", C1, "chat", True, False), ("C4Dark", "C4", "The whole page, dark, English, phone", C4, "full", True, False)]


def check(sid, body, lang):
    plain = re.sub(r"<[^>]+>", " ", body)
    for pat in B.BARRED + [r"ធនាគារ", r"\bbest match", r"\brelevan", r"\d\s*%", r"[០-៩]\s*%"]:
        assert not re.search(pat, plain, re.I), "%s/%s: barred %r" % (sid, lang, pat)
    assert B.EMBLEM_SIG not in body and "<hr" not in body.lower() and "&lt;" not in body, "%s: the emblem, or the typist's markup shown as text" % sid
    sources = [p[l] for p in D["shown"].values() for l in ("khmer", "pali") if l in p] + [h["line"] for h in D["all"] + D["sutta"]]
    allowed = {re.sub("[\u200b\u200c\u200d\ufeff\\s]", "", x) for x in (D["term"], D["quote"], D["anger"])}
    for m in re.findall(r"<mark>(.*?)</mark>", body, re.S):
        m = html.unescape(m)
        assert any(m in s for s in sources) and re.sub("[\u200b\u200c\u200d\ufeff\\s]", "", m) in allowed, "%s: a mark on words no tool located" % sid
    return body


def board(sid, key, render, kind, lang, dark=False, desk=False, cssv=""):
    km = lang == "km"; t = (lambda e, k="": k) if km else (lambda e, k="": e)
    scr = '<div class="scr">%s%s</div>' % (check(sid, render(t), lang), webfoot(t, dark) if kind == "web" else "")
    sk = lambda *w: '<div class="sk" aria-hidden="true">%s</div>' % "".join('<i style="width:%d%%"></i>' % x for x in w)
    if kind == "chat":
        body = ('<div class="hostbar">%s<span>[ %s ]</span><span class="r"></span></div><div class="thread"><div class="me">%s</div>%s%s%s<div class="composer">%s</div></div>'
                % (MENU, t("Your AI assistant", "ជំនួយការ AI របស់អ្នក"), t(*ASKED[key]), sk(72), scr, sk(94, 88, 46), t("Write a message", "សរសេរសារ")))
    elif kind == "full":
        body = '<div class="hostbar">%s<span>[ %s ]</span><span class="r"></span></div>%s' % (CLOSE, t("Your AI assistant", "ជំនួយការ AI របស់អ្នក"), scr)
    else:
        body = '<div class="webtop"><span>mcp.siliconwat.com/read</span><span class="round" aria-label="%s">%s</span></div>%s' % (t("Share", "ចែករំលែក"), B.SHARE, scr)
    cls = " ".join(x for x in (lang, kind, "dark" if dark else "", "desk" if desk else "") if x)
    band = '<div class="band">Khmer: our draft, not yet reviewed · ភាសាខ្មែរ៖ សេចក្តីព្រាងរបស់យើង មិនទាន់បានពិនិត្យ</div>' if km else ""
    return """<!doctype html>
<html lang="%s" class="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=%d">
<meta name="googlebot" content="noindex,nofollow"><meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow"><meta name="yandex" content="noindex,nofollow">
<title>Chat screens, drawings · %s</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="stylesheet" href="chat.css?v=%s">
</head>
<body>
%s%s
</body>
</html>
""" % (lang, cls, DW if desk else W, sid, cssv, band, body.replace("℠", '<span class="sm">℠</span>'))


def webfoot(t, dark):
    return '<div class="webfoot"><span>%s</span><span class="seg">%s</span></div>' % (t("Silicon Wat ℠ · What you look up is not recorded.", "Silicon Wat ℠ · អ្វីដែលអ្នកស្វែងរក មិនត្រូវបានកត់ត្រាទុកទេ។"),
        "".join("<span%s>%s</span>" % (' class="on"' if i == 0 else "", x) for i, x in enumerate(t(("System", "Light", "Dark"), ("ប្រព័ន្ធ", "ភ្លឺ", "ងងឹត")))))


def main():
    css = fill(io.open(os.path.join(HERE, "chat.base.css"), encoding="utf-8").read()) + ".sm{font-size:.6em;vertical-align:.55em;line-height:0}\n"
    io.open(os.path.join(HERE, "chat.css"), "w", encoding="utf-8").write(css)
    v = hashlib.sha256(css.encode()).hexdigest()[:8]
    hp = os.path.join(HERE, "heights.json"); hts = json.load(io.open(hp)) if os.path.exists(hp) else {}
    hh = lambda f, base=H: max(base, int(hts.get(f, base)))
    boards, rows = [], []
    def put(f, *a, **k): io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(board(*a, cssv=v, **k))
    y = 0
    for lang, name in (("en", "English"), ("km", "Khmer")):
        fs = []
        for i, (sid, title, render, kind) in enumerate(SCREENS):
            f = sid + ("" if lang == "en" else "Km") + ".html"; put(f, sid, sid, render, kind, lang); fs.append(f)
            boards.append({"file": f, "page": PAGE, "title": "%s · %s, %s, phone" % (sid[1:], title, name), "w": W, "h": hh(f), "x": i * (W + 80), "y": y})
        y += max(hh(f) for f in fs) + 160
    x = 0
    for sid, key, title, render, kind, dark, desk in EXTRA:
        f = sid + ".html"; put(f, sid, key, render, kind, "en", dark=dark, desk=desk); w = DW if desk else W
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f, DH if desk else H), "x": x, "y": y}); x += w + 80
    cp = os.path.join(HERE, "canvas.json"); old = json.load(io.open(cp, encoding="utf-8"))     # every other page is another generator's
    canvas = {"pages": [p for p in old["pages"] if p["id"] != PAGE] + [{"id": PAGE, "name": "mcp.siliconwat.com · screens in an AI assistant’s chat"}],
              "artboards": [a for a in old["artboards"] if a["page"] != PAGE] + boards, "annotations": [], "launch": old["launch"]}
    io.open(cp, "w", encoding="utf-8").write(json.dumps(canvas, ensure_ascii=False, indent=1))
    print("%d chat boards written · chat.css v=%s" % (len(boards), v))


if __name__ == "__main__": main()
