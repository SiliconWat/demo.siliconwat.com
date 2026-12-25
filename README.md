# demo.siliconwat.com

Three surfaces' drawings, one tab each on the wall:

**The chat screens** (tab *screens in an AI assistant's chat*, `pick-chat.py` + `build-chat.py`, 2026-12-19): what the Khmer Tipiṭaka
server at `mcp.siliconwat.com` can show inside a person's own AI assistant. Two screens, results and a page, each on a phone in English
and Khmer, in the chat and full screen, with a web page from the same file for people with no assistant; two computer screens and a dark
pass.
- **Real:** every line of the canon and every count, cut from the pinned release by `pick-chat.py`, which checks its count against the
  server's own. A mark sits only on words the server located: nothing lines up the Pāli with the Khmer.
- **Made up:** the people's messages. The assistant is never named and its words are gray lines.
- **Left out on purpose:** inside the chat, the share button and the theme switch (the assistant's app has both jobs); everywhere, a visit
  count (the page's address names what is being read).
- The boards load no font: the real screen may load nothing from outside, so they show the reader's own.
- Rebuild: `python3 pick-chat.py && python3 build-chat.py && python3 measure.py && python3 build-chat.py`, then the index and the wall.

**The `siliconwat.com` landing** (tab *the landing*, `build-landing.py`, 2026-12-02): *Thus have I heard*, the teaching passed on, as
four steps of one scroll. A bundle of palm-leaf manuscripts untied beside a clay reading lamp, its first leaf incised with the Pāli words that
open most of the suttas; the Buddhist Institute's printed volumes, 110 in three baskets; one volume open, a printed page facing the same
opening typed, one line lit; the three baskets at first light, with the Buddha's words that the teaching is the teacher after him. Each
step on a phone in English and Khmer, step 1 on a computer, steps 3–4 in dark. Drawn flat here; the page itself will be 3D. The header
title is *Buddha AI ℠*, and the first view says it is not the Buddha.
- **Real:** every line of the canon on these boards, quoted as typed in the CC0 transcription (Pāli and Khmer, the Buddhist Institute
  edition; the English of DN 16 is Bhikkhu Sujato's, SuttaCentral, CC0). **Never drawn:** a Buddha image, any figure, a bot, a seat, an
  altar, a halo, a wheel, a stupa, or an offering (the lamp is a reading lamp beside the leaves).
- Rebuild: `python3 build-boards.py && python3 build-landing.py`, then `measure.py` and both again (below). Each generator keeps the
  other's page in `canvas.json`. Private refusals live in a gitignored `barred.local.txt`; without it the build says so.
- **The prototype** (`landing.html`, phase 3, the front door's first *Start here*) scrolls one camera through the same four steps in 3D,
  built in code (`landing-scene.src.js`, three.js 0.187.0, every shape generated, nothing downloaded; the incised words are drawn in the
  page's own Noto Serif Khmer and are quoted in its HTML). `build-landing.py` writes the page; the scene is bundled into
  `landing-scene.js` outside the repo's folder, so no `node_modules` lands here:

  ```sh
  B=$(mktemp -d) && (cd $B && npm init -y >/dev/null && npm i three@0.187.0 esbuild@0.25)
  NODE_PATH=$B/node_modules $B/node_modules/.bin/esbuild landing-scene.src.js --bundle --minify --format=esm --target=es2020,safari16 --outfile=landing-scene.js
  python3 build-landing.py && python3 build-index.py && python3 build-og.py og-landing.png
  ```

  `?debug` shows the scroll position, frame rate and frame time; `?stills` shows the four drawn stills instead of the 3D (what reduced
  motion, Save-Data and no WebGL2 get); `?beat=N` jumps to step N; `?lang=km` opens in Khmer.

**The finder**, which moves to `buddha.siliconwat.com` at its launch (nothing is served there yet; tab *the finder*), below.

Drawings of `siliconwat.com` v1, **the finder**: a free page where a person asks in their own words, in Khmer or English, and
sees the typed pages of the Khmer Tipiṭaka (the Buddhist Institute edition, 1927–69) that may answer, with the lines
highlighted. It writes no answers of its own. Every screen is drawn on a phone in English and Khmer, with two desktop
screens and a dark pass.

**Front door:** <https://demo.siliconwat.com/> · **The wall** (every screen at once): <https://demo.siliconwat.com/wall.html>

## What is real and what is not

- **Real:** every passage, its volume and its printed page. They are quoted from the CC0 transcription by Se Mong Ly
  (លី ម៉ុង សែ), released on Hugging Face as `siliconwat/khmer-tipitaka-transcription`, by `pick-passages.py`; each highlight is
  an exact span of its typed page, and the build refuses one that is not.
- **Made up:** the questions, the recent and saved questions, and the counts in a results summary (marked *illustrative*).
- **Placeholders:** the icon (Silicon Wat's own mark is not settled) and the explainer, drawn as a still until it is made.
- **The Khmer** is our own draft until a native reader approves it; every Khmer board says so.

## The walkthrough

`finder.html` (the front door's *Start here*): one page you can drive on a phone, built by `build-walk.py` from the SAME screen
functions as the drawings (`build-boards.py` with its `WALK` hooks on, which leave every board byte-identical when off). It
searches nothing: one fixed example (anger) and one no-close-match example (smartphones); typing anything else says so.

## Rebuild

```sh
python3 pick-passages.py           # only when the quoted pages change (reads the released dataset)
python3 -m http.server 8333 --bind 127.0.0.1 &   # measure.py reads the boards over HTTP (127.0.0.1, never localhost)
python3 build-boards.py            # the boards + board.css + canvas.json, from the brand layer
python3 measure.py                 # each board's real height → heights.json
python3 build-boards.py            # again, so canvas.json carries the measured heights
python3 build-walk.py              # the walkthrough, from the same screens
node kit/shots.mjs                 # covers, both front pages, the wall and the link-preview card
python3 kit/check.py               # the template is the released one, untouched
node scripts/check-brand.mjs       # the vendored brand layer still matches brand.lock
```

⛔ Never hand-edit a generated file (`*.html`, `board.css`, `chat.css`, `chat-passages.json`, `landing.css`, `canvas.json`, `heights.json`, the icons, `og.png`, `og-finder.png`,
`og-landing.png`, `landing-scene.js`).

## What the build refuses

*Sign in*, the regulated words, a percentage outside the About screen, a countdown, a streak or a ranking, an AI model or
vendor named, the heart, any line that puts words in the Buddha's mouth, and a highlight that is not on a typed page.

These are drawings. They search nothing and charge nothing. Hidden from search by named crawler, shareable by link; there is
deliberately no `robots.txt` (a disallow would break link previews). Visits are counted without cookies.

## The front page and the wall (2026-12-25)

They come from the template every demo site shares: `kit/` is a copy of `brand.333.eco/demo/`, never edited here. This site's own words, colors and groups are in `demo.json`. After any change: `node kit/shots.mjs`, then `python3 kit/check.py`. The drawings themselves are not touched by it: they are dated records.
