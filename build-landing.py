#!/usr/bin/env python3
"""Generate the siliconwat.com landing's artboards (roadmap A775(c)) and write them into canvas.json as the page "landing",
beside the finder's boards (build-boards.py keeps this page; this file keeps the finder's).

    python3 build-boards.py && python3 build-landing.py      # then measure, both again, index, wall (see README)

The spec is private; these drawings follow it. The scene is DRAWN here in flat SVG as a stand-in for the 3D scene of phase 3,
"Thus have I heard" (founder 2026-12-02): the teaching passed on. A bundle of palm-leaf manuscripts untied beside a clay
reading lamp, its first leaf incised with the Pali words that open most of the suttas · the leaves become the Buddhist
Institute's printed volumes, 110 in three baskets · one volume open, a printed page facing the same opening typed, one line
lit (what the finder does) · the three baskets at first light. The header title is Buddha AI (founder 2026-12-02), so the
first view says Buddha AI is not the Buddha.

A Silicon Wat surface: no B-Emblem and no heart. ⛔ No Buddha image, no figure of any kind, no bot, no seat, cushion, dais,
altar, halo, wheel or stupa is drawn; ⛔ no offering is drawn either (no flowers, incense or joined hands, nothing set before the
leaves): the lamp is a reading lamp BESIDE them, and the offering lives in the finder card's words. Every Pali and Khmer line
of the canon is quoted as TYPED in the Buddhist Institute's CC0 transcription (never the CST text); the one English line of
the canon is Bhikkhu Sujato's (SuttaCentral, CC0), never ours. Every board's rendered text is checked against everything
build-boards.py refuses, plus BARRED below, plus barred.local.txt if this machine has one (gitignored). The Khmer of our own
sentences is OURS and UNREVIEWED; every Khmer board says so.
"""
import hashlib, importlib.util, io, json, os, re
from brand import fill

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("boards", os.path.join(HERE, "build-boards.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)  # definitions only: build-boards.py runs main() under __name__ == "__main__"

W, H, DW, DH = B.W, B.H, B.DW, B.DH
PAGE = "landing"
BARRED = B.BARRED + [r"\bask the buddha", r"\b(talk|speak|chat)(ing)? (to|with) the buddha", r"the buddha (answers|replies|speaks)",
                     r"\bevery sutta", r"\b(has|have) typed (them|it|the)", r"living tipi\S*ka substrate", r"\bavatar",
                     r"\bapp store\b", r"google play", r"\bdownload",
                     r"\bhomeless", r"developing", r"\bstupa\b", r"\baltar\b", r"\bthrone\b", r"\bincense\b",
                     r"\bbuddha ai (is|was) the buddha", r"\bsign[\s-]?up\b"]
_LOCAL = os.path.join(HERE, "barred.local.txt")
if os.path.exists(_LOCAL):
    BARRED += [l.strip() for l in io.open(_LOCAL, encoding="utf-8") if l.strip() and not l.startswith("#")]
else:
    print("build-landing: barred.local.txt is absent on this machine; only the public list is checked")

# The canon, as TYPED (Buddhist Institute edition, the CC0 transcription; the dataset's `page` is the SCAN OPENING, and the
# printed number is read from the leaf's own first line: vol. 16, opening 321 prints ៣២១). Romanized by
# SW/tipitaka-khmer/tools/khmer_pali.py from the typed Khmer script, never from the CST text.
EVAM = ("evamme sutaṃ", "ឯវម្មេ សុតំ")                     # e.g. vol. 15, opening 1 (the Pali leaf); typed 123 times
HEARD_KM = "ខ្ញុំបានស្តាប់មកយ៉ាងនេះ"                        # the edition's own Khmer, typed 397 times
DN16 = {"pali": ("yo vo ānanda mayā dhammo ca vinayo ca desito paññatto so vo mamaccayena satthā",
                 "យោ វោ អានន្ទ មយា ធម្មោ ច វិនយោ ច ទេសិតោ បញ្ញត្តោ សោ វោ មមច្ចយេន សត្ថា"),
        # Khmer: the facing leaf of the same opening, as typed (its spellings kept, never corrected)
        "km": "ម្នាលអានន្ទ ធម៌ណាក្តី វិន័យណាក្តី ដែលតថាគតសំដែងហើយ បញ្ញត្តហើយ ដល់អ្នកទាំងឡាយ លុះអណើះឥតអំពីតថាគតទៅ ធម៌ និងវិន័យនោះ ជាគ្រូរបស់អ្នកទាំងឡាយ",
        # English: Bhikkhu Sujato, SuttaCentral bilara-data dn16:6.1.5 (CC0, its LICENSE.md read 2026-12-02)
        "en": "The teaching and training that I have taught and pointed out for you shall be your Teacher after my passing."}


# ── a tiny seeded random, so the drawings are identical on every build ─────────────────────────────────────────────
def rng(seed):
    s = [seed]
    def r():
        s[0] = (s[0] * 1103515245 + 12345) % 2147483648
        return s[0] / 2147483648
    return r


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def defs(p, top="@NIGHT@", low="@NIGHT_2@", lamp=None):
    """Every id is PREFIXED per drawing (p): unprefixed, two stills on one page resolve to the first one's gradient (.org, 12/02)."""
    g = ('<linearGradient id="%s-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
         '<filter id="%s-glow" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
         '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
         '<filter id="%s-soft" x="-80%%" y="-80%%" width="260%%" height="260%%"><feGaussianBlur stdDeviation="9"/></filter>' % (p, top, low, p, p))
    if lamp:
        g += ('<radialGradient id="%s-lamp" cx="%s" cy="%s" r="%s" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="@LAMP@" stop-opacity=".42"/>'
              '<stop offset=".45" stop-color="@LAMP@" stop-opacity=".12"/><stop offset="1" stop-color="@LAMP@" stop-opacity="0"/></radialGradient>' % ((p,) + lamp))
    return "<defs>%s</defs>" % g


def lamp(p, x, y, s=1.0):
    """A small clay oil lamp, its flame lit: a READING lamp, set beside the leaves, ⛔ never before them (no offering is drawn)."""
    return ('<g><ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@CLAY_EDGE@"/><path d="M%s %sq%s %s %s 0z" fill="@CLAY@"/>'
            '<path d="M%s %sl%s %s l%s 0z" fill="@CLAY@"/>'
            '<path d="M%s %sq%s %s 0 %s q%s %s 0 %sz" fill="@LAMP@" filter="url(#%s-glow)"/>'
            '<path d="M%s %sq%s %s 0 %s q%s %s 0 %sz" fill="@LAMP_CORE@"/></g>'
            % (n(x), n(y + 1 * s), n(17 * s), n(3.2 * s), n(x - 17 * s), n(y), n(17 * s), n(14 * s), n(34 * s),
               n(x + 13 * s), n(y - 1 * s), n(11 * s), n(-6 * s), n(-6 * s),
               n(x + 22 * s), n(y - 7 * s), n(-6 * s), n(-9 * s), n(-20 * s), n(6 * s), n(9 * s), n(20 * s), p,
               n(x + 22 * s), n(y - 9 * s), n(-2.6 * s), n(-5 * s), n(-11 * s), n(2.6 * s), n(5 * s), n(11 * s)))


def leaf(x, y, w, h, fill_="@LEAF@", holes=True):
    """One palm leaf: a long thin strip with rounded ends and the two string holes of a satra."""
    out = '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="@LEAF_EDGE@" stroke-width=".7"/>' % (n(x), n(y), n(w), n(h), n(h / 2.2), fill_)
    if holes:
        for hx in (x + w * 0.36, x + w * 0.74):  # where the string passes: the words are written AROUND the holes
            out += '<circle cx="%s" cy="%s" r="%s" fill="@INCISE@" opacity=".55"/>' % (n(hx), n(y + h / 2), n(max(1.2, h * 0.09)))
    return out


# ── step 1: the palm-leaf bundle untied beside the lamp; the first leaf lies in front, its words incised ──────────────
TOP1 = 150  # the viewBox starts here: the dark sky above the bundle was empty, and pushed the first view's words off a small phone


def leaves_svg(w=390, h=476, label="", p="s1"):  # the empty table below the leaf trimmed too (the same read)
    r = rng(11)
    o = [defs(p, lamp=("312", "300", "260")), '<rect width="%d" height="%d" fill="url(#%s-sky)"/>' % (w, h, p),
         '<rect width="%d" height="%d" fill="url(#%s-lamp)"/>' % (w, h, p)]
    o.append('<path d="M0 318L%d 318L%d %dL0 %dz" fill="@TABLE@"/>' % (w, w, h, h))
    o.append('<path d="M0 318L%d 318" stroke="@TABLE_EDGE@" stroke-width="1.2"/>' % w)
    for k in range(5):  # the grain of a plain wooden table
        yy = 336 + k * 38
        o.append('<path d="M0 %d Q%d %d %d %d" stroke="@TABLE_2@" stroke-width="1" fill="none" opacity=".7"/>' % (yy, w // 2, yy + 6 - r() * 12, w, yy))
    # the bundle: two wooden covers and the leaves between them, the cord loose (it has been untied)
    bx, by, bw = 34, 262, 250
    o.append('<rect x="%d" y="%d" width="%d" height="9" rx="3" fill="@COVER@"/>' % (bx - 4, by + 40, bw + 8))
    for i in range(9):
        o.append(leaf(bx + r() * 4 - 2, by + 37 - i * 4.2, bw, 5.2, "@LEAF@" if i % 2 else "@LEAF_2@", holes=False))
    o.append('<rect x="%d" y="%d" width="%d" height="8" rx="3" fill="@COVER_2@"/>' % (bx - 4, by - 2, bw + 8))
    for hx in (bx + bw * 0.3, bx + bw * 0.7):
        o.append('<circle cx="%s" cy="%d" r="1.6" fill="@INCISE@"/>' % (n(hx), by + 2))
    o.append('<path d="M%s %d C%s %d %s %d %s %d" stroke="@CORD@" stroke-width="1.6" fill="none"/>'
             % (n(bx + bw * 0.3), by + 2, n(bx + bw * 0.3 + 30), by - 26, n(bx + bw * 0.3 + 90), by - 8, n(bx + bw * 0.3 + 120), by - 20))
    o.append('<path d="M%s %d C%s %d %s %d %s %d" stroke="@CORD@" stroke-width="1.6" fill="none"/>'
             % (n(bx + bw * 0.7), by + 2, n(bx + bw * 0.7 - 10), by - 30, n(bx + bw * 0.7 + 40), by - 34, n(bx + bw + 30), by + 30))
    # the first leaf, lifted out and lying in front: the words incised and blackened with soot, as a satra is written
    lx, ly, lw, lh = 22, 362, 346, 44
    o.append(leaf(lx, ly, lw, lh))
    o.append('<text x="%d" y="%d" font-family="\'Noto Serif Khmer\',\'Noto Sans Khmer\',serif" font-size="17" fill="@INCISE@">%s</text>'
             % (lx + 26, ly + 28, EVAM[1]))
    for k, (x0, x1) in enumerate(((160, 264), (286, 348))):  # the rest of the line, too small to read, around the second hole
        o.append('<path d="M%d %d h%d" stroke="@INCISE@" stroke-width="2" stroke-dasharray="3 2 6 2 4 3" opacity=".5"/>' % (x0, ly + 22, x1 - x0))
    o.append(lamp(p, 318, 300, 1.0))
    return '<svg class="scene" viewBox="0 %d %d %d" role="img" aria-label="%s">%s</svg>' % (TOP1, w, h - TOP1, label, "".join(o))


# ── step 2: the printed volumes, 110 in three baskets (13 · 64 · 33), on two long shelves, the same lamp ────────────────
BASKETS = [("@SPINE_V@", 13), ("@SPINE_S@", 64), ("@SPINE_A@", 33)]


def spines(x, y, items, r, sw=5.0, gap=0.6, hmin=96, hmax=112):
    out, cx = [], x
    for color, k in items:
        if color is None:
            cx += k
            continue
        hh = hmin + r() * (hmax - hmin)
        out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(cx), n(y - hh), n(sw), n(hh), color))
        # bands and a shaded edge in dark ink, so they read on all three basket colors (gold vanished on yellow and orange)
        out.append('<path d="M%s %sh%s M%s %sh%s" stroke="@INCISE@" stroke-width=".9" opacity=".45"/>'
                   % (n(cx + .6), n(y - hh + 9), n(sw - 1.2), n(cx + .6), n(y - 12), n(sw - 1.2)))
        out.append('<path d="M%s %sv%s" stroke="@INCISE@" stroke-width=".8" opacity=".3"/>' % (n(cx + sw - .4), n(y - hh), n(hh)))
        cx += sw + gap
    return "".join(out), cx


def shelf_svg(w=390, h=520, label="", p="s2"):
    r = rng(23)
    o = [defs(p, lamp=("306", "462", "420")), '<rect width="%d" height="%d" fill="url(#%s-sky)"/>' % (w, h, p),
         '<rect width="%d" height="%d" fill="url(#%s-lamp)"/>' % (w, h, p)]
    v, s, a = (["@SPINE_V@"] * 13), (["@SPINE_S@"] * 64), (["@SPINE_A@"] * 33)
    row1 = [(c, 1) for c in v] + [(None, 10)] + [(c, 1) for c in s[:40]]
    row2 = [(c, 1) for c in s[40:]] + [(None, 10)] + [(c, 1) for c in a]
    for row, base in ((row1, 214), (row2, 372)):
        width = sum(k if c is None else 5.6 for c, k in row) - 0.6
        x0 = (w - width) / 2
        body, _ = spines(x0, base, row, r)
        o.append(body)
        o.append('<rect x="%s" y="%d" width="%s" height="8" fill="@SHELF@"/>' % (n(x0 - 14), base, n(width + 28)))
        o.append('<path d="M%s %dh%s" stroke="@TABLE_EDGE@" stroke-width="1"/>' % (n(x0 - 14), base, n(width + 28)))
    # where they came from: the leaf bundle, small, at the foot of the shelves
    o.append('<path d="M0 452L%d 452L%d %dL0 %dz" fill="@TABLE@"/>' % (w, w, h, h))
    for i in range(5):
        o.append(leaf(36 + i * 1.5, 470 - i * 3.6, 120, 4.6, "@LEAF@" if i % 2 else "@LEAF_2@", holes=False))
    o.append('<rect x="34" y="474" width="126" height="6" rx="2" fill="@COVER@"/>')
    o.append(lamp(p, 300, 470, 0.8))
    return '<svg class="scene" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, label, "".join(o))


# ── step 3: one volume open: the printed Pali page, and facing it the same opening TYPED; one line lit ───────────────────
def page_svg(w=390, h=520, label="", p="s3"):
    r = rng(37)
    o = [defs(p, lamp=("195", "60", "340")), '<rect width="%d" height="%d" fill="url(#%s-sky)"/>' % (w, h, p),
         '<rect width="%d" height="%d" fill="url(#%s-lamp)"/>' % (w, h, p)]
    top, bot, gx = 64, 452, w / 2
    o.append('<path d="M20 %dQ%s %d %s %dL%s %dQ%s %d 20 %dz" fill="@PAGE_2@"/>' % (top + 6, n(gx / 2), top - 4, n(gx), top + 8, n(gx), bot + 6, n(gx / 2), bot - 2, bot + 4))
    o.append('<path d="M%s %dQ%s %d %d %dL%d %dQ%s %d %s %dz" fill="@TYPED@"/>'
             % (n(gx), top + 8, n(gx + gx / 2), top - 4, w - 20, top + 6, w - 20, bot + 4, n(gx + gx / 2), bot - 2, n(gx), bot + 6))
    o.append('<path d="M%s %dL%s %d" stroke="@BAR_2@" stroke-width="2" opacity=".5"/>' % (n(gx), top + 8, n(gx), bot + 6))
    o.append('<rect x="%s" y="%d" width="10" height="%d" fill="@NIGHT@" opacity=".08"/>' % (n(gx - 10), top + 8, bot - top))
    # the printed leaf (left): a page number, a heading, lines set in print
    o.append('<path d="M%s %dh14" stroke="@BAR_2@" stroke-width="3" stroke-linecap="round"/>' % (n(gx / 2 + 3), top + 26))
    for k in range(17):
        yy = top + 52 + k * 21
        ln = 112 + r() * 34 if k % 6 != 5 else 60 + r() * 30
        o.append('<path d="M38 %dh%s" stroke="@BAR_2@" stroke-width="3.4" stroke-linecap="round" opacity=".8"/>' % (yy, n(ln)))
    # the typed leaf (right): the same opening, typed, clean and even; ONE line lit, as the finder marks its strongest match
    lit = 8
    for k in range(17):
        yy = top + 52 + k * 21
        ln = 118 + r() * 26 if k % 6 != 5 else 64 + r() * 28
        if k == lit:
            o.append('<rect x="%s" y="%d" width="%s" height="14" rx="4" fill="@LAMP@" opacity=".55" filter="url(#%s-glow)"/>' % (n(gx + 12), yy - 7, n(ln + 14), p))
        o.append('<path d="M%s %dh%s" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % (n(gx + 19), yy, n(ln), "@INCISE@" if k == lit else "@BAR@"))
    return '<svg class="scene" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, label, "".join(o))


# ── step 4: first light on a plain; the three baskets as three stacks of books (13 · 64 · 33), the sun beside them ──────
def dawn_svg(w=390, h=380, label="", p="s4"):
    r = rng(41)
    o = [defs(p, top="@DAWN_2@", low="@DAWN@"), '<rect width="%d" height="%d" fill="url(#%s-sky)"/>' % (w, h, p)]
    o.append('<circle cx="352" cy="196" r="34" fill="@SUN@" filter="url(#%s-soft)" opacity=".9"/><circle cx="352" cy="196" r="20" fill="@SUN@"/>' % p)
    o.append('<path d="M0 240L%d 240L%d %dL0 %dz" fill="@PLAIN@"/>' % (w, w, h, h))
    for k in range(4):
        o.append('<path d="M0 %dL%d %d" stroke="@PLAIN_2@" stroke-width="1" opacity=".8"/>' % (262 + k * 30, w, 262 + k * 30))
    # canon order left to right (Vinaya, Suttas, Abhidhamma): each basket as LOW PILES of at most 16 books (13 · 16+16+16+16 · 17+16),
    # so nothing rises like a tower or a building; the sun to one SIDE, never behind a center
    base, x = 300, 34
    for color, k in BASKETS:
        piles = [16] * (k // 16) + ([k % 16] if k % 16 else [])
        if color == "@SPINE_A@":
            piles = [17, 16]
        for m in piles:
            for i in range(m):
                bw = 32 + r() * 5
                o.append('<rect x="%s" y="%s" width="%s" height="2.6" rx=".6" fill="%s"/>' % (n(x + 17 - bw / 2 + r() * 2 - 1), n(base - (i + 1) * 3.1), n(bw), color))
                o.append('<path d="M%s %sh%s" stroke="@INCISE@" stroke-width=".5" opacity=".35"/>' % (n(x + 17 - bw / 2 + 2), n(base - (i + 1) * 3.1 + 2.3), n(bw - 4)))
            o.append('<path d="M%s %dL%s %dL%s %dz" fill="@PLAIN_2@" opacity=".55"/>' % (n(x), base, n(x - m * 1.6), base + 7, n(x + 34), base))
            x += 38
        x += 18
    return '<svg class="scene" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, label, "".join(o))


# ── small spot drawings for the cards (Default 5), stroke-only so they follow the theme ──────────────────────────────────
def spot(kind):
    a = 'stroke="currentColor" fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "finder":
        body = ('<rect x="10" y="5" width="28" height="38" rx="3" %s/><path d="M15 13h18M15 19h18M15 31h18M15 37h11" %s/>'
                '<path d="M15 25h16" stroke="var(--accent)" stroke-width="2.4" stroke-linecap="round"/>' % (a, a))
    elif kind == "native":
        body = ('<rect x="14" y="4" width="20" height="40" rx="4" %s/><path d="M22 39h4" %s/>'
                '<path d="M18 13h12M18 18h9M18 23h12M18 28h7" %s/><circle cx="34" cy="10" r="3" fill="var(--accent)" stroke="none"/>' % (a, a, a))
    else:
        body = ('<path d="M5 30h38" %s/><path d="M8 24h32M7 18h34" %s/><circle cx="17" cy="18" r="1.4" %s/><circle cx="31" cy="18" r="1.4" %s/>'
                '<path d="M12 36h24" stroke="var(--accent)" stroke-width="2.2" stroke-linecap="round"/>' % (a, a, a, a))
    return '<svg class="spot" width="48" height="48" viewBox="0 0 48 48" aria-hidden="true">%s</svg>' % body


SHARE = B.SHARE


def header(t, km):
    langs = "".join('<span%s><b>%s</b></span>' % (' class="on"' if (i == 0) == (not km) else "", x) for i, x in enumerate(("EN", "ខ្មែរ")))
    # the header title is Buddha AI (founder 2026-12-02: "header title is "Buddha AI ℠"")
    return ('<header><span class="hl"><span class="wm">Buddha AI ℠</span></span><span class="hr"><span class="seg">%s</span>'
            '<span class="sharebtn" aria-label="%s">%s</span></span></header>' % (langs, t("Share", "ចែករំលែក"), SHARE))


# ── the words, ONE copy: the boards (and later the prototype) read them, so they cannot drift ──────────────────────────
COPY = {
    "drawn": ("[ a drawing of the 3D scene ]", "[ គំនូរនៃទិដ្ឋភាព 3D ]"),
    "scroll": ("Scroll", "រំកិលចុះក្រោម"),
    "lab1": ("Night, beside a small clay reading lamp: a bundle of palm-leaf manuscripts, untied, and on its first leaf, incised in Khmer script, "
             "the Pāli words evamme sutam, Thus have I heard",
             "ពេលយប់ ក្បែរចង្កៀងអានដីឥដ្ឋតូចមួយ៖ បាច់សាស្ត្រាស្លឹករឹតមួយដែលស្រាយចំណង ហើយនៅលើស្លឹកទីមួយ មានពាក្យបាលី ឯវម្មេ សុតំ ចារជាអក្សរខ្មែរ"),
    "cap1a": ("“Thus have I heard.”", "«%s»" % HEARD_KM),
    "src1": ("%s: the Pāli words, as Cambodia's Buddhist Institute printed them" % EVAM[0], "%s៖ ពាក្យបាលី តាមការបោះពុម្ពរបស់ពុទ្ធសាសនបណ្ឌិត្យ" % EVAM[1]),
    "cap1b": ("Most of the suttas, the Buddha's discourses, open with these words: the teaching was heard, remembered and passed on.",
              "សូត្រភាគច្រើន ដែលជាព្រះធម្មទេសនារបស់ព្រះពុទ្ធ ចាប់ផ្តើមដោយពាក្យទាំងនេះ៖ ព្រះធម៌ត្រូវបានស្តាប់ ចងចាំ ហើយបន្តតៗគ្នាមក។"),
    # the condition of the offering ruling (12/02), with the header naming Buddha AI: said in the FIRST view
    "not": ("Buddha AI ℠ is not the Buddha. It is a design for finding what the teaching says.",
            "Buddha AI ℠ មិនមែនជាព្រះពុទ្ធទេ។ វាជាការរចនាមួយ សម្រាប់ស្វែងរកអ្វីដែលព្រះធម៌បង្រៀន។"),
    "lab2": ("The leaves become printed books: the volumes of the Buddhist Institute's edition on two long shelves, in three baskets, lit by the same lamp",
             "ស្លឹករឹតក្លាយជាសៀវភៅបោះពុម្ព៖ ភាគនានានៃការបោះពុម្ពរបស់ពុទ្ធសាសនបណ្ឌិត្យ លើធ្នើវែងពីរ ជាបិដកបី បំភ្លឺដោយចង្កៀងដដែល"),
    "cap2a": ("In Phnom Penh, from 1927 to 1969, the Buddhist Institute printed the canon in Pāli and Khmer, in 110 volumes.",
              "នៅភ្នំពេញ ពីឆ្នាំ ១៩២៧ ដល់ឆ្នាំ ១៩៦៩ ពុទ្ធសាសនបណ្ឌិត្យបានបោះពុម្ពព្រះត្រៃបិដក ជាភាសាបាលី និងភាសាខ្មែរ ចំនួន ១១០ ក្បាល។"),
    "cap2b": ("Three baskets: the Vinaya, the Suttas and the Abhidhamma.", "បិដកទាំងបី៖ វិន័យបិដក សុត្តន្តបិដក និងអភិធម្មបិដក។"),
    "lab3": ("One volume open: a printed page of Pāli and, facing it, the same opening typed; one line is lit",
             "សៀវភៅមួយក្បាលបើកចំហ៖ ទំព័របាលីដែលបោះពុម្ព ហើយទល់មុខវា ទំព័រដដែលដែលបានវាយជាអក្សរ៖ បន្ទាត់មួយភ្លឺឡើង"),
    "cap3a": ("A father and son are typing them, page by page, and the typed text is free for anyone.",
              "ឪពុក និងកូនប្រុស កំពុងវាយអត្ថបទទាំងនេះ ម្តងមួយទំព័រ ហើយអត្ថបទដែលវាយរួច គឺឥតគិតថ្លៃសម្រាប់អ្នកគ្រប់គ្នា។"),
    "cap3b": ("Ask a question, and the finder would show where the typed text says something, never an answer of its own.",
              "សួរសំណួរមួយ ហើយកម្មវិធីស្វែងរក នឹងបង្ហាញកន្លែងដែលអត្ថបទដែលវាយរួចនិយាយអំពីរឿងនោះ ដោយមិនដែលឆ្លើយដោយពាក្យរបស់ខ្លួនឡើយ។"),
    "work": ("What exists, and what is planned", "អ្វីដែលមាន និងអ្វីដែលគ្រោងទុក"),
    "lab4": ("First light over a plain: the three baskets as three stacks of books, the sun coming up beside them",
             "ពន្លឺព្រឹកព្រលឹមលើវាលមួយ៖ បិដកទាំងបីជាគំនរសៀវភៅបី ហើយព្រះអាទិត្យរះនៅក្បែរ"),
    "src4": ("DN 16 · the Pāli from the Buddhist Institute's edition, vol. 16, p. 321 · English by Bhikkhu Sujato, SuttaCentral (CC0)",
             "ទីឃនិកាយ មហាបរិនិព្វានសូត្រ · ពុទ្ធសាសនបណ្ឌិត្យ ភាគ ១៦ ទំព័រ ៣២១"),
    "cap4b": ("After the Buddha, the teaching he left is the teacher. Buddha AI ℠ would point to it, never take its place.",
              "ក្រោយព្រះពុទ្ធ ព្រះធម៌ដែលព្រះអង្គបន្សល់ទុក គឺជាគ្រូ។ Buddha AI ℠ នឹងចង្អុលទៅរកព្រះធម៌ ដោយមិនដែលយកកន្លែងរបស់ព្រះធម៌ឡើយ។"),
    "jewels": ("The Three Jewels", "ត្រៃរតនៈ"),
    "jewels1": ("Silicon Wat keeps one site for each of the Buddha, the Dharma and the Sangha.",
                "Silicon Wat មានគេហទំព័រមួយ សម្រាប់ព្រះពុទ្ធ ព្រះធម៌ និងព្រះសង្ឃ នីមួយៗ។"),
    "about": ("About Buddha AI ℠", "អំពី Buddha AI ℠"),
    "operated": ("Operated by Thon Ly until Silicon Wat ℠ is a nonprofit · support@siliconwat.com",
                 "ដំណើរការដោយ Thon Ly រហូតដល់ Silicon Wat ℠ ក្លាយជាអង្គការមិនរកប្រាក់ចំណេញ · support@siliconwat.com"),
    "visits": ("Visits are counted without cookies.", "ការចូលមើលត្រូវបានរាប់ដោយគ្មានខូគី។"),
    # the founder line (founder 2026-12-01, "let's go with Reciter"): never the CEO clause on a Silicon Wat page
    "founder": ('<a href="https://thonly.org">Thon Ly</a> is the Founder · <a href="https://missaquarius.com">Miss Aquarius℠ Titleholder</a> is the Reciter',
                '<a href="https://thonly.org">Thon Ly</a> ជាស្ថាបនិក · <a href="https://missaquarius.com">Miss Aquarius℠ Titleholder</a> ជាអ្នកសូត្រ'),
    "themes": (("System", "Light", "Dark"), ("ប្រព័ន្ធ", "ភ្លឺ", "ងងឹត")),
}
JEWELS = [(("Buddha", "ព្រះពុទ្ធ"), ("siliconwat.com · you are here", "siliconwat.com · អ្នកនៅទីនេះ"), None, True),
          (("Dharma", "ព្រះធម៌"), ("siliconwat.dev", "siliconwat.dev"), "https://siliconwat.dev", False),
          (("Sangha", "ព្រះសង្ឃ"), ("siliconwat.org", "siliconwat.org"), "https://siliconwat.org", False)]
DRAWN = COPY["drawn"]

# (kind, kicker or None, title, body, chip, [go words, go url, live link?])
CARDS = [
    # the finder: OFFERED to the Buddha (founder 12/02, "3 as an offering"), both names on the card ("3"); ⛔ NO link before the
    # transcriber's blind judging is done and the finder's own /launch (A708): the address is plain text
    ("finder", ("Buddha AI ℠", "Buddha AI ℠"), ("Find it in the Tipiṭaka", "ស្វែងរកក្នុងព្រះត្រៃបិដក"),
     ("Offered to the Buddha, at buddha.siliconwat.com. It is not the Buddha, and it writes no answers: it shows where the typed text says "
      "something, with the volume and the page.",
      "ថ្វាយព្រះពុទ្ធ នៅ buddha.siliconwat.com។ វាមិនមែនជាព្រះពុទ្ធទេ ហើយវាមិនសរសេរចម្លើយណាមួយឡើយ៖ វាបង្ហាញកន្លែងដែលអត្ថបទដែលវាយរួច"
      "និយាយអំពីរឿងនោះ ព្រមទាំងភាគ និងទំព័រ។"),
     ("Being tested", "កំពុងសាកល្បង"), None, "buddha.siliconwat.com", False),
    # the native apps = the full Buddha AI of the Living Tipitaka paper (founder 12/02); planned, ⛔ no store link, no date, no avatar
    ("native", None, ("Buddha AI ℠ for Android and iOS", "Buddha AI ℠ សម្រាប់ Android និង iOS"),
     ("Planned: the full Buddha AI. You would talk with it by text or voice, in Khmer or English, and it would answer in its own words "
      "with the typed page cited, never as the Buddha speaking. A conversation stays private unless its person chooses to share it; "
      "shared ones would be sorted after the canon's three baskets, a living Tipiṭaka kept as commentary, never as canon.",
      "គ្រោងទុក៖ Buddha AI ពេញលេញ។ អ្នកនឹងអាចសន្ទនាជាមួយវា ដោយសរសេរ ឬនិយាយ ជាភាសាខ្មែរ ឬអង់គ្លេស ហើយវានឹងឆ្លើយដោយពាក្យរបស់ខ្លួន "
      "ព្រមទាំងយោងទំព័រដែលវាយរួច ដោយមិនដែលនិយាយក្នុងនាមជាព្រះពុទ្ធឡើយ។ ការសន្ទនានីមួយៗ នៅជាឯកជន លុះត្រាតែម្ចាស់ជ្រើសរើសចែករំលែក។ "
      "ការសន្ទនាដែលបានចែករំលែក នឹងត្រូវរៀបចំតាមបិដកទាំងបី ជាព្រះត្រៃបិដករស់មួយ ដែលរក្សាទុកជាអត្ថាធិប្បាយ មិនដែលជាព្រះត្រៃបិដកខ្លួនឯងឡើយ។"),
     ("Planned", "គ្រោងទុក"), ("Read the design ↗", "អានការរចនា ↗"), "thonly.org/research/buddha-ai-living-tipitaka", True),
    ("typed", None, ("The typed Khmer Tipiṭaka", "ព្រះត្រៃបិដកខ្មែរ ដែលវាយជាអក្សរ"),
     ("Typed by Se Mong Ly with his son, from the Buddhist Institute's edition: free for anyone, people and machines alike.",
      "វាយដោយ លី ម៉ុង សែ ជាមួយកូនប្រុស ពីការបោះពុម្ពរបស់ពុទ្ធសាសនបណ្ឌិត្យ៖ ឥតគិតថ្លៃសម្រាប់អ្នកគ្រប់គ្នា ទាំងមនុស្ស និងម៉ាស៊ីន។"),
     ("Free · CC0", "ឥតគិតថ្លៃ · CC0"), ("The typed text ↗", "អត្ថបទដែលវាយរួច ↗"), "huggingface.co/datasets/siliconwat/khmer-tipitaka-transcription", True),
]


def cards(t):
    out = []
    for kind, kick, title, body, chip, gowords, url, _live in CARDS:
        k = '<span class="kick">%s</span>' % t(*kick) if kick else ""
        go = ('<span class="go">%s</span><span class="url">%s</span>' % (t(*gowords), url)) if gowords else '<span class="url plain">%s</span>' % url
        out.append('<div class="card">%s%s<h2>%s</h2><p>%s</p><span class="chip">%s</span>%s</div>' % (spot(kind), k, t(*title), t(*body), t(*chip), go))
    return "".join(out)


def lab(t, key):
    """A scene's label is an ATTRIBUTE: plain text only, never the markup keep() adds to a Khmer line."""
    return re.sub(r"<[^>]+>", "", t(*COPY[key]))


def quote(t):
    return ('<div class="quote"><p class="pali" lang="pi">%s</p><p class="tr">%s</p><span class="src">%s</span></div>'
            % (t(*DN16["pali"]), t("“%s”" % DN16["en"], DN16["km"]), t(*COPY["src4"])))


def L1(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><span class="not">%s</span><p class="cap2">%s</p><p class="cap2">%s</p>'
            '<span class="drawn">%s</span><span class="cue">%s ↓</span></div>'
            % (header(t, km), leaves_svg(label=lab(t, "lab1")), t(*COPY["cap1a"]), t(*COPY["not"]), t(*COPY["src1"]), t(*COPY["cap1b"]),
               t(*DRAWN), t(*COPY["scroll"])))


def L2(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            % (header(t, km), shelf_svg(label=lab(t, "lab2")), t(*COPY["cap2a"]), t(*COPY["cap2b"]), t(*DRAWN)))


def L3(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            '<h2 class="wh">%s</h2>%s'
            % (header(t, km), page_svg(label=lab(t, "lab3")), t(*COPY["cap3a"]), t(*COPY["cap3b"]), t(*DRAWN), t(*COPY["work"]), cards(t)))


def L4(t, km, dark=False):
    themes = "".join('<span%s>%s</span>' % (' class="on"' if i == (2 if dark else 0) else "", x) for i, x in enumerate(t(*COPY["themes"])))
    jewels = "".join('<div class="jewel%s"><b>%s</b><span>%s</span></div>' % (" here" if here else "", t(*name), t(*where))
                     for name, where, _href, here in JEWELS)
    founder = re.sub(r' href="[^"]*"', "", t(*COPY["founder"]))  # a drawing links nowhere
    return ('<div class="hero dawn">%s%s%s<p class="cap2">%s</p><span class="drawn">%s</span></div>'
            '<h2 class="wh">%s</h2><p class="cap2">%s</p>%s<a class="about">%s →</a>'
            '<div class="lfoot"><p>%s</p><p>%s</p><div class="row2"><span class="who">%s</span><span class="seg">%s</span></div></div>'
            % (header(t, km), dawn_svg(label=lab(t, "lab4")), quote(t), t(*COPY["cap4b"]), t(*DRAWN),
               t(*COPY["jewels"]), t(*COPY["jewels1"]), jewels, t(*COPY["about"]), t(*COPY["operated"]), t(*COPY["visits"]), founder, themes))


def D1(t, km):
    return ('<div class="hero">%s<div class="split"><div><p class="cap1">%s</p><span class="not">%s</span><p class="cap2">%s</p><p class="cap2">%s</p>'
            '<span class="drawn">%s</span></div>%s</div></div>'
            % (header(t, km), t(*COPY["cap1a"]), t(*COPY["not"]), t(*COPY["src1"]), t(*COPY["cap1b"]), t(*DRAWN), leaves_svg(label=lab(t, "lab1"))))


SCREENS = [("1", "Thus have I heard: the palm leaves", L1), ("2", "The printed volumes, in three baskets", L2),
           ("3", "The page typed, one line lit, and the cards", L3), ("4", "First light, the Buddha's last words, the Three Jewels, the footer", L4)]


def keep(km):
    """Safari (iOS 17.0 and 26.5) breaks a Khmer line BEFORE the repetition sign ៗ (/safari's record): keep such a word whole."""
    return re.sub(r"([ក-៿]+ៗ)", r'<span style="white-space:nowrap">\1</span>', km)


def page(sid, render, lang, dark=False, desk=False):
    km = lang == "km"
    t = (lambda e, k: keep(k) if isinstance(k, str) else k) if km else (lambda e, k: e)
    body = render(t, km, dark) if render is L4 else render(t, km)
    body = body.replace("℠", '<span class="sm">℠</span>')
    plain = re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>", " ", body, flags=re.S))
    labels = " ".join(re.findall(r'aria-label="([^"]*)"', body))
    for pat in BARRED + ([r"ធនាគារ"] if km else []):
        for where, text in (("text", plain), ("label", labels)):
            assert not re.search(pat, text, re.I), "L%s/%s: barred %r in the %s" % (sid, lang, pat, where)
    assert not re.search(r"\d\s*%|[០-៩]\s*%", plain), "L%s/%s: a percentage" % (sid, lang)
    assert B.EMBLEM_SIG not in body, "L%s: the B-Emblem path is in a Silicon Wat board" % sid
    assert "<a " not in re.sub(r"<a class=\"about\">", "", body), "L%s/%s: a drawing links nowhere" % (sid, lang)
    if not km:
        assert not re.search(r"[ក-៿]", re.sub(r"<svg.*?</svg>", "", body, flags=re.S).replace("ខ្មែរ", "")), "L%s/en: Khmer outside the toggle" % sid
    if sid == "1":  # the offering ruling's condition, with Buddha AI in the header: said in the FIRST view
        assert re.search(r"is not the Buddha|មិនមែនជាព្រះពុទ្ធ", plain), "L1/%s: the first view must say Buddha AI is not the Buddha" % lang
    band = "Khmer: our draft, not yet reviewed · ភាសាខ្មែរ៖ សេចក្តីព្រាងរបស់យើង មិនទាន់បានពិនិត្យ" if km else ""
    cls = " ".join(c for c in (lang, "dark" if dark else "", "desk" if desk else "") if c)
    return """<!doctype html>
<html lang="%s" class="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=%d">
<meta name="googlebot" content="noindex,nofollow"><meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow"><meta name="yandex" content="noindex,nofollow">
<title>siliconwat.com landing drawings · %s</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<style>[hidden]{display:none!important}</style>
%s
<link rel="stylesheet" href="board.css?v=@CSSV@">
<link rel="stylesheet" href="landing.css?v=@LCSSV@">
</head>
<body>
%s<div class="app">
%s
</div>
</body>
</html>
""" % (lang, cls, DW if desk else W, sid, B.FONTS, '<div class="band">%s</div>' % band if band else "", fill(body))


def main():
    lcss = fill(io.open(os.path.join(HERE, "landing.base.css"), encoding="utf-8").read())
    io.open(os.path.join(HERE, "landing.css"), "w", encoding="utf-8").write(lcss)
    lv = hashlib.sha256(lcss.encode()).hexdigest()[:8]
    cv = hashlib.sha256(io.open(os.path.join(HERE, "board.css"), "rb").read()).hexdigest()[:8]
    hpath = os.path.join(HERE, "heights.json")
    hts = json.load(io.open(hpath)) if os.path.exists(hpath) else {}
    hh = lambda f, base=H: max(base, int(hts.get(f, base)))
    stamp = lambda s: s.replace("@CSSV@", cv).replace("@LCSSV@", lv)
    boards, files = [], {}
    for i, (sid, title, render) in enumerate(SCREENS):
        for lang in ("en", "km"):
            f = "L%s%s.html" % (sid, "" if lang == "en" else "Km")
            files[f] = (stamp(page(sid, render, lang)), "%s · %s, %s, phone" % (sid, title, "English" if lang == "en" else "Khmer"), W, i, lang)
    y_km = max([H] + [hh(f) for f, v in files.items() if v[4] == "en"]) + 160
    for f, (doc, title, w, i, lang) in files.items():
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(doc)
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f), "x": i * (W + 80), "y": 0 if lang == "en" else y_km})
    y3 = y_km + max([H] + [hh(f) for f, v in files.items() if v[4] == "km"]) + 160
    x = 0
    for f, sid, render, title, dark, desk in (("LD1.html", "1", D1, "1 · Thus have I heard, English, desktop", False, True),
                                               ("L3Dark.html", "3", L3, "3 · The page typed and the cards, dark pass, English, phone", True, False),
                                               ("L4Dark.html", "4", L4, "4 · First light, the Three Jewels and the footer, dark pass, English, phone", True, False)):
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(stamp(page(sid, render, "en", dark=dark, desk=desk)))
        w = DW if desk else W
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f, DH if desk else H), "x": x, "y": y3})
        x += w + 80
    # MERGE: keep the finder's page and boards (build-boards.py owns them); the landing is siliconwat.com's front, so it comes first
    cpath = os.path.join(HERE, "canvas.json")
    old = json.load(io.open(cpath, encoding="utf-8")) if os.path.exists(cpath) else {"pages": [], "artboards": []}
    pages = [{"id": PAGE, "name": "siliconwat.com · the landing"}] + [p for p in old["pages"] if p["id"] != PAGE]
    canvas = {"pages": pages, "artboards": boards + [a for a in old["artboards"] if a["page"] != PAGE], "annotations": [],
              "launch": {"page": PAGE, "view": "canvas"}}
    io.open(cpath, "w", encoding="utf-8").write(json.dumps(canvas, ensure_ascii=False, indent=1))
    print("%d landing artboards written · landing.css v=%s · canvas pages: %s" % (len(boards), lv, ", ".join(p["id"] for p in pages)))


if __name__ == "__main__":
    main()
