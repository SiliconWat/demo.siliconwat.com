#!/usr/bin/env python3
"""Generate index.html from canvas.json: the front door cannot drift from the artboards.

    python3 build-index.py
"""
import hashlib, io, json, os, html
from brand import fill

HERE = os.path.dirname(os.path.abspath(__file__))
c = json.load(io.open(os.path.join(HERE, "canvas.json"), encoding="utf-8"))
order = [p["id"] for p in c["pages"]]
row = lambda b: (
    '<li><a href="%s?v=%s&w=%d">%s</a><span class="m">%d px wide</span></li>' % (b["file"], hashlib.sha256(io.open(os.path.join(HERE, b["file"]), "rb").read()).hexdigest()[:8], b["w"], html.escape(b["title"]), b["w"]))
boards = sorted(c["artboards"], key=lambda b: (order.index(b["page"]), b["y"], b["x"]))
rows = "".join('<h2 id="%s">%s</h2><ul>%s</ul>' % (p["id"], html.escape(p["name"]), "".join(row(b) for b in boards if b["page"] == p["id"])) for p in c["pages"])
page = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="googlebot" content="noindex,nofollow">
<meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow">
<meta name="yandex" content="noindex,nofollow">
<script src="./analytics.js"></script>
<title>siliconwat.com: drawings</title>
<meta property="og:type" content="website">
<meta property="og:url" content="https://demo.siliconwat.com/">
<meta property="og:site_name" content="siliconwat.com: drawings">
<meta property="og:title" content="siliconwat.com: drawings">
<meta property="og:description" content="A free finder for the Khmer Tipiṭaka: ask in your own words, see the typed pages that may answer, the lines highlighted. Drawn in English and Khmer. These are drawings: they search and charge nothing.">
<meta property="og:image" content="https://demo.siliconwat.com/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="siliconwat.com on a dark ground, with a line of Pāli in Khmer script.">
<link rel="manifest" href="site.webmanifest">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="icon" type="image/png" sizes="96x96" href="favicon-96x96.png">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<meta name="description" content="Drawings of siliconwat.com: a free finder for the Khmer Tipiṭaka. English and Khmer.">
<meta name="twitter:title" content="siliconwat.com: drawings">
<meta name="twitter:description" content="A free finder for the Khmer Tipiṭaka: ask in your own words, see the typed pages that may answer, the lines highlighted. Drawn in English and Khmer. These are drawings: they search and charge nothing.">
<meta name="twitter:image" content="https://demo.siliconwat.com/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="@ACCENT@">
<style>[hidden]{display:none!important}
:root{--bg:@L_BG@;--fg:@L_INK@;--dim:@L_INK_DIM@;--line:@L_LINE@;--acc:@ACCENT@}
@media (prefers-color-scheme:dark){:root{--bg:@D_BG@;--fg:@D_INK@;--dim:@D_INK_DIM@;--line:@D_LINE@;--acc:@ACCENT_DARK@}}
body{margin:0;padding:2.5rem 16px 4rem;background:var(--bg);color:var(--fg);font:1rem/1.6 system-ui,sans-serif}
main{max-width:36rem;margin:0 auto}
h1{font-size:1.9rem;line-height:1.2;margin:0 0 .5rem}
.top{display:flex;justify-content:flex-end;margin:-1.5rem 0 1rem}
.share{display:inline-flex;align-items:center;gap:.4rem;border:1px solid var(--line);border-radius:999px;background:none;color:var(--fg);font:inherit;font-size:.9rem;padding:.4rem .9rem;cursor:pointer}
.share svg{width:18px;height:18px}
#toast{position:fixed;left:50%%;bottom:24px;transform:translateX(-50%%);background:var(--fg);color:var(--bg);border-radius:999px;padding:.5rem 1rem;font-size:.9rem}
p{color:var(--dim)}
.start{display:block;border:1px solid var(--acc);border-radius:1rem;padding:1rem 1.2rem;margin:1.5rem 0;color:var(--fg);text-decoration:none}
.start b{color:var(--acc)}
h2{font-size:1.1rem;margin:2.2rem 0 .4rem}
ul{list-style:none;margin:0;padding:0}
li{display:flex;justify-content:space-between;gap:1rem;padding:.8rem 0;border-top:1px solid var(--line)}
li a{color:var(--fg)} .m{color:var(--dim);font-size:.85rem;white-space:nowrap}
small{display:block;margin-top:2rem;color:var(--dim)}</style>
</head>
<body>
<main>
<div class="top"><button type="button" class="share" id="share" aria-label="Share this page"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>Share</button></div>
<h1>siliconwat.com: drawings</h1>
<p>Drawings of three Silicon Wat<span style="font-size:.6em;vertical-align:.55em;line-height:0">&#8480;</span> surfaces. <b>siliconwat.com</b> becomes a landing, <i>Thus have I heard</i>: the teaching passed on, from palm leaf to printed volume to the typed page. Buddha AI is not the Buddha. <b>The finder</b>, offered to the Buddha, moves to buddha.siliconwat.com at its launch: a person asks in their own words, in Khmer or English, and sees the typed pages of the Buddhist Institute's edition that may answer, the lines marked. It writes no answers of its own. <b>The chat screens</b> show the same typed pages inside the AI assistant a person already uses: a search, and a page with the words it found marked. These are drawings and prototypes: nothing here charges anyone.</p>
<p>The icon is a placeholder: Silicon Wat's own mark is not settled.</p>
<a class="start" href="landing.html"><b>Start here: the siliconwat.com landing, working</b><br>Scroll through it in 3D, in English or Khmer. A prototype: it charges nobody.</a>
<a class="start" href="finder.html"><b>Start here: try the finder</b><br>A walkthrough you can drive: ask, see the pages, open one, switch to the Pāli, copy a passage, keep or delete your questions. One fixed example; it searches nothing.</a>
<a class="start" href="#chat"><b>New: the screens inside an AI assistant’s chat</b><br>The Khmer Tipiṭaka opened in a chat: results, a page, the facing Pāli. English and Khmer.</a>
<a class="start" href="wall.html"><b>Every screen on one wall</b><br>Drag to pan, pinch to zoom, tap a screen to open it.</a>
%s
<small>These are drawings. They search nothing and charge nothing, and nothing here is live. The Khmer is our own draft until a native reader approves it. Hidden from search by named crawler; shareable by link. Visits to this site are counted without cookies.</small>
</main>
<div id="toast" hidden>Link copied</div>
<script>
document.getElementById("share").addEventListener("click", async () => {
  const url = location.href.split("?")[0], text = document.querySelector('meta[name="description"]').content;
  try { if (navigator.share) { await navigator.share({ title: document.title, text, url }); return; } }
  catch (e) { if (e && e.name === "AbortError") return; }
  try { await navigator.clipboard.writeText(url); const t = document.getElementById("toast"); t.hidden = false; setTimeout(() => { t.hidden = true; }, 2200); }
  catch { window.prompt("", url); }
});
</script>
</body>
</html>
""" % rows
page = fill(page)
io.open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
print("index.html written: %d artboards" % len(boards))

# Re-stamp the tracker reference from the file's own hash so a change is never served stale.
import subprocess as _sp
_sp.run(["python3", os.path.join(HERE, "stamp-analytics.py")], check=True)
