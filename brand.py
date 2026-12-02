"""Reads the vendored brand layer (brand/, guarded by scripts/check-brand.mjs). Shared by every generator here.

This is a Silicon Wat surface, so it vendors the neutrals (tokens.css) and NOT the B-Emblem: the emblem stands for the
B in HeartBank and does not belong on a Silicon Wat page. The icon here is a placeholder until Silicon Wat's own mark
is settled (ICON below), marked [ PLACEHOLDER ICON ] wherever it is shown large.
"""
import io, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
_TOK = io.open(os.path.join(HERE, "brand", "tokens.css"), encoding="utf-8").read()

# ── this surface's own, in ONE place: every generator imports these, none types its own ─────────────────────────────
# Silicon Wat's accent, shared with demo.siliconwat.dev and .org (the body palette has no pinned hex yet, A383): #c2410c (Tailwind
# orange-700) and its dark twin #fdba74. Used on links and chips only. Provisional.
ACCENT, ACCENT_DARK = "#c2410c", "#fdba74"
# The drawn scan: paper and print ink. An illustration of a printed page, not a neutral, so it does not invert in dark.
PAPER, PRINT = "#f3ecdc", "#2a2420"
# The landing's scene (siliconwat.com, A775(c), "Thus have I heard"): a palm-leaf bundle under a clay reading lamp, the printed
# volumes in three baskets, an open volume typed, the three baskets at first light. Illustration colors: like a picture they stay
# fixed in dark mode. ⛔ No figure, seat, altar or offering is drawn: the basket colors are on BOOKS only, never on a figure. Provisional.
SCENE = {"NIGHT": "#15110d", "NIGHT_2": "#2a2018", "TABLE": "#3a2b1f", "TABLE_2": "#4a3829", "TABLE_EDGE": "#5b4533",
         "LAMP": "#ffd38a", "LAMP_CORE": "#fff3cf", "CLAY": "#9c6b46", "CLAY_EDGE": "#6e4a2f",
         "LEAF": "#dcc592", "LEAF_2": "#c4a76e", "LEAF_EDGE": "#8d7144", "INCISE": "#33241a", "CORD": "#cdbf9c",
         "COVER": "#5c3b25", "COVER_2": "#78502f", "TRIM": "#c9a24a", "SHELF": "#2f2318",
         # the three baskets in their OWN colors (founder 2026-12-02: "the three official colors"), as the estate's Tipitaka reader
         # bedok.siliconwat.org draws them (src/index.css .basket1-3): Vinaya yellow-400 · Suttanta orange-400 · Abhidhamma red-700
         "SPINE_V": "#facc15", "SPINE_S": "#fb923c", "SPINE_A": "#b91c1c", "SPINE_HI": "#fff3cf",
         "PAGE": "#f3ecdc", "PAGE_2": "#e7dcc4", "TYPED": "#fbf8f1", "BAR": "#cbc1ad", "BAR_2": "#a99f8b",
         "DAWN": "#f3c9a6", "DAWN_2": "#fbe3c9", "SUN": "#ffe2a3", "PLAIN": "#e2c9a2", "PLAIN_2": "#d4b78c",
         "DUSK_INK": "#f6f1e4", "DAWN_INK": "#2b2030"}

# The placeholder icon: a page with three printed lines, drawn in a 24-unit box. NOT a mark; Silicon Wat's own is unsettled.
ICON_GLYPH = ('<rect x="5" y="3" width="14" height="18" rx="2.2" fill="none" stroke="{c}" stroke-width="1.8"/>'
              '<path d="M8.5 8h7M8.5 12h7M8.5 16h4.5" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>')


def icon_svg(color, size=22, cls="ico"):
    return ('<svg class="%s" width="%d" height="%d" viewBox="0 0 24 24" aria-label="[ PLACEHOLDER ICON ]">%s</svg>'
            % (cls, size, size, ICON_GLYPH.format(c=color)))


def tok(name):
    m = re.search(r"^\s*--%s:\s*([^;]+);" % re.escape(name), _TOK, re.M)
    if not m:
        raise SystemExit("brand: brand/tokens.css has no --%s; sync the brand layer" % name)
    return re.sub(r"\s+", "", m.group(1))


def fill(text, keys=("bg", "surface", "surface-2", "line", "line-strong", "ink", "ink-dim", "ink-faint", "scrim")):
    """Replace @L_BG@-style placeholders with the vendored neutrals, then refuse any left unfilled."""
    for k in keys:
        for p in ("l", "d"):
            text = text.replace("@%s_%s@" % (p.upper(), k.upper().replace("-", "_")), tok("%s-%s" % (p, k)))
    text = text.replace("@ACCENT@", ACCENT).replace("@ACCENT_DARK@", ACCENT_DARK).replace("@PAPER@", PAPER).replace("@PRINT@", PRINT)
    for _k, _v in SCENE.items():
        text = text.replace("@%s@" % _k, _v)
    left = re.findall(r"@[A-Z_0-9]+@", text)
    assert not left, "unfilled brand placeholder(s): %s" % sorted(set(left))
    return text
