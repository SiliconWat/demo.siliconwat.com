// The siliconwat.com landing's 3D scene, prototype (A775(c), /build phase 3), modeled on demo.siliconwat.org's. Bundled by the
// README's step (three@0.187.0 + esbuild, in a temporary folder so no node_modules lands here). Nothing is downloaded but this
// file: every shape is generated below, one unit = one meter.
//
// What it draws, "Thus have I heard" (founder 2026-12-02): the teaching passed on. ⛔ No Buddha image, no figure of any kind, no
// seat, cushion, dais, throne, altar, halo, wheel or stupa, and NO OFFERING (no flowers, incense, row of candles, joined hands,
// cloth, tray or stand). The lamp is a READING lamp beside the leaves (to their right), never set before them.
//   0 night: a bundle of palm-leaf manuscripts (a Khmer satra: long thin leaves between two wooden covers, two string holes, the
//     cord loose) on a plain wooden table; the first leaf lifted out in front, incised with ឯវម្មេ សុតំ (the words come from the
//     page's own HTML, #scene-words; drawn in the page's Noto Serif Khmer once it has loaded)
//   1 the printed volumes: 110 on long shelves in three baskets, a gap between baskets, 13 yellow · 64 orange · 33 red, lit by
//     the same lamp
//   2 one volume open: a printed page of Pāli facing the same opening typed; ONE typed line lights up warmly
//   3 first light on a plain: the three baskets as LOW piles (≤ 17 books: 13 · 16+16+16+16 · 17+16), the sun low to one side
// ⛔ Quiet: no neon, hologram, glowing grid, spinning object or flicker. It renders only when the scroll moves it.
// The flicker fix (.org, 12/01): logarithmic depth, near plane 0.5 m, and NO stacked flat layers: every mark (the incised words,
// the string holes, the spine bands, the printed and typed lines, the lit line) is painted into its own object's texture, and
// every object that rests on another is a solid whose touching faces are back to back.
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, InstancedMesh, Object3D, BoxGeometry, CylinderGeometry, SphereGeometry,
  LatheGeometry, PlaneGeometry, TubeGeometry, CatmullRomCurve3, MeshStandardMaterial, MeshBasicMaterial, SpriteMaterial, Sprite,
  CanvasTexture, SRGBColorSpace, RepeatWrapping, Color, Vector2, Vector3, PointLight, AmbientLight, HemisphereLight, DirectionalLight,
  AdditiveBlending, MathUtils, Fog, PCFShadowMap, DoubleSide,
} from "three";

const C = JSON.parse(document.getElementById("scene-colors").textContent);
const WORDS = JSON.parse(document.getElementById("scene-words").textContent);
const canvas = document.getElementById("scene");
const root = document.documentElement;
const debug = /[?&]debug\b/.test(location.search);
const snap = /[?&]beat=\d/.test(location.search); // screenshots: jump straight to the scroll position, no easing

function gl2() {
  try { return !!document.createElement("canvas").getContext("webgl2"); } catch (e) { return false; }
}
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const saveData = !!(navigator.connection && navigator.connection.saveData);
if (reduce || saveData || !gl2() || /[?&]stills\b/.test(location.search)) {
  root.classList.add("stills"); // the four drawn stills stand in; nothing below runs
} else {
  try { start(); } catch (e) { root.classList.remove("live"); root.classList.add("stills"); console.error(e); }
}

function seeded(seed) {
  let s = seed;
  return () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648);
}
const sstep = (a, b, x) => { const t = MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

function paint(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  return c;
}

function glowTexture(inner, outer) {
  const c = paint(128, 128, (g) => {
    const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, inner); r.addColorStop(1, outer);
    g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  });
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace;
  return t;
}

function rgba(hex, a) {
  const n = parseInt(hex.slice(1), 16);
  return "rgba(" + (n >> 16) + "," + ((n >> 8) & 255) + "," + (n & 255) + "," + a + ")";
}

function start() {
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", logarithmicDepthBuffer: true });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.autoUpdate = false; // nothing that casts a shadow ever moves: the map is drawn once, when dawn first shows
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); root.classList.remove("live"); root.classList.add("stills"); });
  const aniso = renderer.capabilities.getMaxAnisotropy();
  const scene = new Scene();
  const camera = new PerspectiveCamera(45, 1, 0.5, 900);
  const night = new Color(C.NIGHT), dawn = new Color(C.DAWN), bg = night.clone();
  scene.background = bg;
  scene.fog = new Fog(bg.clone(), 5, 22);
  const o = new Object3D();
  let dirty = true;

  function tex(c, repeat) {
    const t = new CanvasTexture(c);
    t.colorSpace = SRGBColorSpace; t.anisotropy = aniso;
    if (repeat) { t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
    return t;
  }
  // everything in the room fades out at dawn, so its materials are made able to fade (opacity stays 1 until then)
  const roomMats = [];
  const mat = (color, extra) => {
    const m = new MeshStandardMaterial(Object.assign({ color, roughness: 0.86, metalness: 0, transparent: true }, extra || {}));
    roomMats.push(m); return m;
  };

  // ── textures, all painted here ───────────────────────────────────────────────────────────────────────────────────
  function wood(base, line, seed, w, h) {
    return paint(w || 1024, h || 256, (g, W, H) => {
      g.fillStyle = base; g.fillRect(0, 0, W, H);
      const r = seeded(seed);
      g.strokeStyle = line;
      for (let i = 0; i < 44; i++) {
        const y = r() * H, k = 70 + r() * 90;
        g.globalAlpha = 0.18 + r() * 0.3; g.lineWidth = 1 + r() * 2.4;
        g.beginPath(); g.moveTo(0, y);
        for (let x = 0; x <= W; x += 32) g.lineTo(x, y + Math.sin(x / k + i) * 2.5);
        g.stroke();
      }
      g.globalAlpha = 1;
    });
  }
  // the first leaf: pale gold, fibres lengthwise, two string holes; the words incised at the left, the rest of the line as
  // short strokes too small to read, written around the holes (as the SVG still draws it)
  const LEAF_W = 2048, LEAF_H = 256, HOLES = [0.36, 0.74];
  const leafCanvas = paint(LEAF_W, LEAF_H, () => {});
  function drawLeaf(withWords) {
    const g = leafCanvas.getContext("2d"), w = LEAF_W, h = LEAF_H, r = seeded(5);
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, C.LEAF_2); grd.addColorStop(0.14, C.LEAF); grd.addColorStop(0.86, C.LEAF); grd.addColorStop(1, C.LEAF_2);
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.strokeStyle = C.LEAF_EDGE;
    for (let i = 0; i < 64; i++) {
      const y = r() * h; g.globalAlpha = 0.05 + r() * 0.08; g.lineWidth = 1 + r() * 1.6;
      g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + (r() - 0.5) * 6); g.stroke();
    }
    g.globalAlpha = 0.8; g.fillStyle = C.INCISE;
    for (const u of HOLES) { g.beginPath(); g.arc(u * w, h / 2, h * 0.085, 0, Math.PI * 2); g.fill(); }
    g.globalAlpha = 1;
    if (withWords) { // fitted between the leaf's left end and the first hole
      let size = Math.round(h * 0.5);
      g.font = "500 " + size + 'px "Noto Serif Khmer"';
      const room = (HOLES[0] - 0.08) * w, wd = g.measureText(WORDS.incised).width;
      if (wd > room) { size = Math.floor(size * room / wd); g.font = "500 " + size + 'px "Noto Serif Khmer"'; }
      g.fillStyle = C.INCISE; g.textBaseline = "middle";
      g.fillText(WORDS.incised, w * 0.045, h * 0.47);
    }
    g.strokeStyle = C.INCISE; g.lineCap = "round"; g.lineWidth = h * 0.05; g.globalAlpha = 0.42;
    for (const [a, b] of [[HOLES[0] + 0.035, HOLES[1] - 0.025], [HOLES[1] + 0.035, 0.955]]) {
      let x = a * w;
      while (x < b * w) {
        const len = Math.min(16 + r() * 50, b * w - x), y = h * 0.5 + (r() - 0.5) * 5;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x + len, y + (r() - 0.5) * 3); g.stroke();
        x += len + 12 + r() * 18;
      }
    }
    g.globalAlpha = 1;
  }
  drawLeaf(false);
  const leafTex = tex(leafCanvas);
  // the edges of the stacked leaves, seen on the bundle's sides
  const stackTex = tex(paint(512, 256, (g, w, h) => {
    const r = seeded(9); let y = 0;
    while (y < h) {
      const t = 5 + r() * 4;
      g.fillStyle = r() < 0.5 ? C.LEAF : C.LEAF_2; g.fillRect(0, y, w, t);
      g.fillStyle = C.LEAF_EDGE; g.globalAlpha = 0.55; g.fillRect(0, y + t - 1.4, w, 1.4); g.globalAlpha = 1;
      y += t;
    }
  }));
  // the top cover: wood, the two holes the cord passes through
  const coverTopTex = tex(paint(1024, 160, (g, w, h) => {
    g.drawImage(wood(C.COVER_2, C.COVER, 3, w, h), 0, 0);
    g.fillStyle = C.INCISE;
    for (const u of [0.3, 0.7]) { g.beginPath(); g.arc(u * w, h / 2, h * 0.13, 0, Math.PI * 2); g.fill(); }
  }));
  // a spine: white with a thin dark band near the top and the bottom (multiplied by each volume's own basket color)
  const spineTex = tex(paint(64, 256, (g, w, h) => {
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#3a3a3a"; g.fillRect(0, h * 0.085, w, h * 0.022); g.fillRect(0, h * 0.89, w, h * 0.022);
    g.fillStyle = "rgba(0,0,0,.16)"; g.fillRect(w - 5, 0, 5, h); g.fillRect(0, 0, 2, h);
  }));
  // the same spine lying flat in a pile: the bands near its two ends, a dark line where it meets the book below
  const spineFlatTex = tex(paint(256, 32, (g, w, h) => {
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#3a3a3a"; g.fillRect(w * 0.085, 0, w * 0.022, h); g.fillRect(w * 0.89, 0, w * 0.022, h);
    g.fillStyle = "rgba(0,0,0,.45)"; g.fillRect(0, h - 3, w, 3);
    g.fillStyle = "rgba(255,255,255,.0)";
  }));
  // the open volume: a printed page of Pali (dark marks, set in print) and, facing it, the same opening typed (clean even lines)
  const PW = 1024, PH = 1536, LINES = 22, LIT = 9;
  const lineY = (k) => PH * 0.13 + k * (PH * 0.78 / (LINES - 1));
  const printedTex = tex(paint(PW, PH, (g, w, h) => {
    g.fillStyle = C.PAGE; g.fillRect(0, 0, w, h);
    const e = g.createRadialGradient(w * 0.6, h * 0.5, h * 0.25, w * 0.6, h * 0.5, h * 0.8);
    e.addColorStop(0, rgba(C.PAGE_2, 0)); e.addColorStop(1, rgba(C.PAGE_2, 1));
    g.fillStyle = e; g.fillRect(0, 0, w, h);
    const r = seeded(21);
    g.fillStyle = C.INCISE;
    g.fillRect(w * 0.47, h * 0.05, w * 0.06, 14);           // the page number, as a mark
    for (let k = 0; k < LINES; k++) {
      const y = lineY(k), end = k % 7 === 6 ? 0.45 + r() * 0.2 : 0.9;
      let x = w * (k % 7 === 0 ? 0.16 : 0.1);
      while (x < w * end) {
        const word = 28 + r() * 90;
        for (let gx = 0; gx < word; gx += 9 + r() * 7) {   // clusters of marks: a body, now and then a mark above or below
          const gh = 16 + r() * 12;
          g.globalAlpha = 0.72 + r() * 0.2;
          g.fillRect(x + gx, y - gh / 2, 6 + r() * 4, gh);
          if (r() < 0.25) g.fillRect(x + gx, y + gh / 2 + 3, 7, 5);
          if (r() < 0.2) g.fillRect(x + gx + 1, y - gh / 2 - 8, 6, 4);
        }
        x += word + 22 + r() * 10;
      }
    }
    g.globalAlpha = 1;
  }));
  function typed(emissive) {
    return paint(PW, PH, (g, w, h) => {
      const r = seeded(33);
      g.fillStyle = emissive ? "#000000" : C.TYPED; g.fillRect(0, 0, w, h);
      if (!emissive) { g.fillStyle = C.BAR_2; g.fillRect(w * 0.47, h * 0.05, w * 0.06, 12); }
      for (let k = 0; k < LINES; k++) {
        const y = lineY(k), end = k % 7 === 6 ? 0.5 + r() * 0.18 : 0.9;
        if (k === LIT) { // the line the finder marks: its warm ground (in the emissive map, the light itself, soft-edged)
          // soft-edged by shadowBlur (ctx.filter is missing on the iOS floor: there the light would get a hard bright rim)
          g.shadowColor = emissive ? "#b4b4b4" : "transparent"; g.shadowBlur = emissive ? 22 : 0;
          g.fillStyle = emissive ? "#b4b4b4" : rgba(C.LAMP, 0.6);
          g.beginPath(); g.roundRect(w * 0.08, y - 26, w * (end - 0.06), 52, 18); g.fill();
          g.shadowColor = "transparent"; g.shadowBlur = 0;
        }
        let x = w * 0.1;
        g.fillStyle = emissive ? "#000000" : (k === LIT ? C.INCISE : C.BAR);
        while (x < w * end) {
          const word = Math.min(40 + r() * 80, w * end - x);
          g.beginPath(); g.roundRect(x, y - 8, word, 16, 8); g.fill();
          x += word + 20;
        }
      }
    });
  }
  const typedTex = tex(typed(false)), typedGlow = tex(typed(true));
  // the plain: long soft furrows
  const plainTex = tex(paint(64, 256, (g, w, h) => {
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, h);
    g.fillStyle = "rgba(0,0,0,.035)"; g.fillRect(0, h * 0.46, w, h * 0.08);
  }), [300, 400]);

  // ── the room: a plain wooden table, the bookcase behind it, the floor ─────────────────────────────────────────────
  const room = new Group(); scene.add(room);
  const TOP = 0.75; // the table top
  const M = {
    table: mat("#ffffff", { map: tex(wood(C.TABLE, C.TABLE_2, 7), [1, 1]) }), tableEdge: mat(C.TABLE_EDGE),
    shelf: mat("#ffffff", { map: tex(wood(C.SHELF, C.TABLE, 13)) }), shelfDark: mat(C.SHELF),
    cover: mat(C.COVER), cover2: mat(C.COVER_2), coverTop: mat("#ffffff", { map: coverTopTex }),
    stack: mat("#ffffff", { map: stackTex }), leaf: mat("#ffffff", { map: leafTex, roughness: 0.7 }), leafEdge: mat(C.LEAF_2),
    cord: mat(C.CORD), clay: mat(C.CLAY_EDGE, { side: DoubleSide, roughness: 1 }), clayEdge: mat(C.CLAY_EDGE, { roughness: 1 }), wick: mat(C.INCISE),
    page: mat(C.PAGE_2), printed: mat("#ffffff", { map: printedTex, roughness: 0.92 }),
    typed: mat("#ffffff", { map: typedTex, roughness: 0.92, emissive: new Color(C.LAMP), emissiveMap: typedGlow, emissiveIntensity: 0 }),
    bookCover: mat(C.SPINE_S),
  };
  const box = (w, h, d, m, x, y, z, parent) => { const b = new Mesh(new BoxGeometry(w, h, d), m); b.position.set(x, y, z); (parent || room).add(b); return b; };
  box(1.8, 0.05, 0.86, [M.tableEdge, M.tableEdge, M.table, M.tableEdge, M.tableEdge, M.tableEdge], 0, TOP - 0.025, 0);
  for (const x of [-0.84, 0.84]) for (const z of [-0.36, 0.36]) box(0.06, TOP - 0.05, 0.06, M.tableEdge, x, (TOP - 0.05) / 2, z);

  // the bookcase: two long shelves for the 110 volumes, a back, a closed cabinet below
  const BZ = -1.0, BD = 0.3, SHELF_Y = [1.43, 0.96];
  box(0.035, 2.0, BD, M.shelf, -1.42, 1.0, BZ); box(0.035, 2.0, BD, M.shelf, 1.42, 1.0, BZ);
  box(2.88, 2.0, 0.02, M.shelfDark, 0, 1.0, BZ - BD / 2 - 0.01);
  for (const y of [SHELF_Y[0], SHELF_Y[1], 1.99]) box(2.8, 0.03, BD, M.shelf, 0, y - 0.015, BZ);
  box(2.8, SHELF_Y[1] - 0.03, 0.025, M.shelfDark, 0, (SHELF_Y[1] - 0.03) / 2, BZ + BD / 2 - 0.0125);

  // ── step 0: the satra, untied, and the first leaf lifted out in front of it ─────────────────────────────────────────
  const LL = 0.42, LWID = 0.056, BX = -0.04, BZB = -0.07;
  const satra = new Group(); satra.position.set(BX, TOP, BZB); room.add(satra);
  box(LL + 0.012, 0.013, LWID + 0.006, M.cover, 0, 0.0065, 0, satra);
  box(LL, 0.05, LWID, M.stack, 0, 0.013 + 0.025, 0, satra);
  box(LL + 0.012, 0.013, LWID + 0.006, [M.cover2, M.cover2, M.coverTop, M.cover2, M.cover2, M.cover2], 0, 0.063 + 0.0065, 0, satra);
  // the cord, loose: out of one hole, over the cover, off the back and along the table
  const holeX = (u) => -LL / 2 + u * LL;
  const cordPts = [[holeX(0.3), 0.064, 0], [holeX(0.3) + 0.02, 0.09, -0.004], [holeX(0.3) + 0.08, 0.08, -0.02], [holeX(0.3) + 0.12, 0.078, -0.03],
    [holeX(0.3) + 0.15, 0.02, -0.06], [holeX(0.3) + 0.2, 0.003, -0.1], [holeX(0.3) + 0.3, 0.003, -0.12], [holeX(0.3) + 0.36, 0.003, -0.09]];
  satra.add(new Mesh(new TubeGeometry(new CatmullRomCurve3(cordPts.map((p) => new Vector3(p[0], p[1], p[2]))), 64, 0.0019, 6, false), M.cord));
  const cord2 = [[holeX(0.7), 0.064, 0], [holeX(0.7) + 0.01, 0.085, 0.002], [holeX(0.7) + 0.05, 0.08, -0.02], [holeX(0.7) + 0.07, 0.02, -0.045], [holeX(0.7) + 0.09, 0.003, -0.07]];
  satra.add(new Mesh(new TubeGeometry(new CatmullRomCurve3(cord2.map((p) => new Vector3(p[0], p[1], p[2]))), 40, 0.0019, 6, false), M.cord));
  // the first leaf: a thin solid, its far edge resting on the bundle's front, tilted toward the reader; its words in its own texture
  const TILT = 0.42, LT = 0.003;
  const leaf = new Mesh(new BoxGeometry(LL, LT, LWID), [M.leafEdge, M.leafEdge, M.leaf, M.leafEdge, M.leafEdge, M.leafEdge]);
  leaf.rotation.x = TILT;
  leaf.position.set(BX + 0.012, TOP + (LWID / 2) * Math.sin(TILT) + LT, BZB + LWID / 2 + 0.003 + (LWID / 2) * Math.cos(TILT));
  room.add(leaf);

  // the reading lamp: a small clay oil lamp BESIDE the bundle, to its right, its flame lit (⛔ never set before the leaves)
  const LX = BX + LL / 2 + 0.115, LZ = BZB - 0.01;
  const lampG = new Group(); lampG.position.set(LX, TOP, LZ); room.add(lampG);
  const bowl = [[0, 0.003], [0.026, 0], [0.042, 0.01], [0.048, 0.024], [0.045, 0.03], [0.038, 0.027], [0.02, 0.018], [0, 0.016]].map(([x, y]) => new Vector2(x, y));
  lampG.add(new Mesh(new LatheGeometry(bowl, 28), M.clay));
  const spout = new Mesh(new SphereGeometry(0.016, 14, 8), M.clayEdge); spout.scale.set(1, 0.55, 1.7); spout.rotation.y = 0.5; spout.position.set(-0.022, 0.027, 0.042); lampG.add(spout);
  const wick = new Mesh(new CylinderGeometry(0.0022, 0.0022, 0.012, 6), M.wick); wick.position.set(-0.03, 0.034, 0.054); wick.rotation.x = -0.35; lampG.add(wick);
  const FLAME = new Vector3(-0.032, 0.056, 0.057);
  const flameProfile = [[0, 0], [0.0042, 0.004], [0.005, 0.009], [0.0032, 0.017], [0, 0.026]].map(([x, y]) => new Vector2(x, y));
  const flameCore = new Mesh(new LatheGeometry(flameProfile, 14), new MeshBasicMaterial({ color: C.LAMP_CORE, transparent: true, fog: false, side: DoubleSide }));
  flameCore.position.set(FLAME.x, FLAME.y - 0.02, FLAME.z); lampG.add(flameCore);
  const flameOuter = new Mesh(new LatheGeometry(flameProfile, 14), new MeshBasicMaterial({ color: C.LAMP, transparent: true, opacity: 0.55, depthWrite: false, fog: false, side: DoubleSide }));
  flameOuter.scale.set(1.5, 1.25, 1.5); flameOuter.position.set(FLAME.x, FLAME.y - 0.023, FLAME.z); lampG.add(flameOuter);
  const glowMat = new SpriteMaterial({ map: glowTexture(rgba(C.LAMP, 0.6), rgba(C.LAMP, 0)), blending: AdditiveBlending, transparent: true, depthWrite: false, fog: false });
  const glow = new Sprite(glowMat); glow.position.copy(FLAME); glow.scale.set(0.055, 0.07, 1); lampG.add(glow);
  const haloMat = new SpriteMaterial({ map: glowTexture(rgba(C.LAMP, 0.1), rgba(C.LAMP, 0)), blending: AdditiveBlending, transparent: true, depthWrite: false, fog: false });
  const halo = new Sprite(haloMat); halo.position.copy(FLAME); halo.scale.set(0.45, 0.45, 1); lampG.add(halo);

  // ── step 1: the printed volumes on the shelves, 110 in three baskets, a gap between baskets ─────────────────────────
  // instanced: white materials, each volume's basket color set per instance (SPINE_V yellow, SPINE_S orange, SPINE_A red)
  const spineMats = [mat("#ffffff"), mat("#ffffff"), mat("#ffffff"), mat("#ffffff"), mat("#ffffff", { map: spineTex, roughness: 0.75 }), mat("#ffffff")];
  const vols = new InstancedMesh(new BoxGeometry(1, 1, 1), spineMats, 110);
  const cV = new Color(C.SPINE_V), cS = new Color(C.SPINE_S), cA = new Color(C.SPINE_A);
  const rows = [
    [[cV, 13], [null, 0.12], [cS, 40]],   // the upper shelf: the Vinaya, then the Suttas
    [[cS, 24], [null, 0.12], [cA, 33]],   // the lower shelf: the rest of the Suttas, then the Abhidhamma
  ];
  {
    const r = seeded(23); let n = 0;
    rows.forEach((row, ri) => {
      const items = [];
      for (const [c, k] of row) { if (!c) { items.push({ gap: k }); continue; } for (let i = 0; i < k; i++) items.push({ c, t: 0.034 + r() * 0.011, h: 0.25 + r() * 0.032 }); }
      const width = items.reduce((s, it) => s + (it.gap || it.t + 0.0016), 0);
      let x = -width / 2;
      for (const it of items) {
        if (it.gap) { x += it.gap; continue; }
        o.position.set(x + it.t / 2, SHELF_Y[ri] + it.h / 2, BZ + 0.01 + (r() - 0.5) * 0.012);
        o.rotation.set(0, 0, 0); o.scale.set(it.t, it.h, 0.19); o.updateMatrix();
        vols.setMatrixAt(n, o.matrix); vols.setColorAt(n, it.c); n++;
        x += it.t + 0.0016;
      }
    });
  }
  room.add(vols);

  // ── step 2: one volume open on the table, right of the lamp: printed page left, typed page right ─────────────────────
  const OB = new Vector3(0.66, TOP, 0.06);
  const book = new Group(); book.position.copy(OB); book.rotation.y = -0.06; room.add(book);
  box(0.372, 0.008, 0.272, M.bookCover, 0, 0.004, 0, book);
  function pageBlock(side) { // a solid page block whose top curves up from the gutter, as an open book's pages do
    const g = new BoxGeometry(0.178, 0.02, 0.256, 24, 1, 1), pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      if (pos.getY(i) <= 0) continue;
      const u = side < 0 ? (0.089 - pos.getX(i)) / 0.178 : (pos.getX(i) + 0.089) / 0.178; // 0 at the gutter, 1 at the edge
      pos.setY(i, pos.getY(i) + 0.012 * Math.sin(Math.min(1, u * 1.5) * Math.PI / 2) * (1 - 0.3 * Math.pow(u, 3)));
    }
    g.computeVertexNormals();
    const m = new Mesh(g, [M.page, M.page, side < 0 ? M.printed : M.typed, M.page, M.page, M.page]);
    m.position.set(side * 0.0905, 0.008 + 0.01, 0); return m;
  }
  book.add(pageBlock(-1), pageBlock(1));

  // the floor of the room, which becomes the plain at first light (the one flat layer: nothing lies flat on it)
  const ground = new Mesh(new PlaneGeometry(600, 600), new MeshStandardMaterial({ color: C.NIGHT_2, map: plainTex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // ── step 3: first light, the three baskets as low piles on the plain (13 · 16+16+16+16 · 17+16), canon order left to right ──
  const pileMats = [0, 1, 2, 3, 4, 5].map((i) => new MeshStandardMaterial({ color: "#ffffff", roughness: 0.8, transparent: true, opacity: 0,
                                                                          map: i === 4 ? spineFlatTex : null }));
  const piles = new InstancedMesh(new BoxGeometry(1, 1, 1), pileMats, 110);
  piles.castShadow = true;
  {
    const r = seeded(41), T = 0.021; let n = 0, x = 0;
    const set = [[cV, [13]], [cS, [16, 16, 16, 16]], [cA, [17, 16]]];
    const span = 0.3 + 6 * 0.4 + 2 * 0.24;
    x = -span / 2 + 0.15;
    set.forEach(([c, ps], si) => {
      ps.forEach((m) => {
        for (let i = 0; i < m; i++) {
          o.position.set(x + (r() - 0.5) * 0.014, T * i + T / 2, (r() - 0.5) * 0.014);
          o.rotation.set(0, (r() - 0.5) * 0.07, 0); o.scale.set(0.3 - r() * 0.012, T - 0.0004, 0.21); o.updateMatrix();
          piles.setMatrixAt(n, o.matrix); piles.setColorAt(n, c); n++;
        }
        x += 0.4;
      });
      if (si < 2) x += 0.24;
    });
  }
  piles.visible = false; scene.add(piles);

  // ── light: the one lamp at night; at first light the sun, low and to one side, and the open sky ──────────────────────
  const amb = new AmbientLight(C.LAMP, 0.36); scene.add(amb);
  const hemi = new HemisphereLight(C.DAWN_2, C.PLAIN, 0); scene.add(hemi);
  const lamp = new PointLight(C.LAMP, 1.6, 0, 1.15); lamp.position.set(LX + FLAME.x - 0.02, TOP + FLAME.y + 0.13, LZ + FLAME.z + 0.02); scene.add(lamp);
  const sunLight = new DirectionalLight(C.SUN, 0); sunLight.castShadow = true;
  sunLight.shadow.mapSize.set(1024, 1024); sunLight.shadow.bias = -0.0004; sunLight.shadow.normalBias = 0.01;
  Object.assign(sunLight.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 20 });
  scene.add(sunLight, sunLight.target);
  const sunMat = new SpriteMaterial({ map: glowTexture(rgba(C.SUN, 1), rgba(C.SUN, 0)), blending: AdditiveBlending, transparent: true, depthWrite: false, fog: false, opacity: 0 });
  const sunCore = new Sprite(sunMat);
  const skyMat = new SpriteMaterial({ map: glowTexture(rgba(C.DAWN_2, 0.9), rgba(C.DAWN_2, 0)), transparent: true, depthWrite: false, fog: false, opacity: 0 });
  const skyGlow = new Sprite(skyMat);
  scene.add(skyGlow, sunCore);

  // ── the four camera stops (meters): L on a wide screen (the words sit lower left), P on a phone (the words sit at the
  // bottom, so the subject is lifted into the space above them by the view offset oy; ox shifts it sideways)
  const K = [
    { L: { pos: [0.14, 1.36, 1.0], at: [0.05, 0.79, -0.05], fov: 38, ox: -0.17, oy: 0.06 },     // 0 the leaves and the lamp
      P: { pos: [0.1, 1.71, 1.3], at: [0.05, 0.79, -0.04], fov: 48, ox: 0, oy: 0.15 } },
    { L: { pos: [-0.85, 1.5, 2.55], at: [0.15, 1.12, -0.98], fov: 44, ox: -0.09, oy: 0.05 },      // 1 the volumes on the shelves
      P: { pos: [-2.7, 1.55, 3.1], at: [-0.25, 1.17, -0.66], fov: 57, ox: 0, oy: 0.12 } },
    { L: { pos: [0.6, 1.5, 0.74], at: [0.66, 0.78, 0.07], fov: 40, ox: -0.16, oy: 0.04 },        // 2 the open volume, one line lit
      P: { pos: [0.66, 1.74, 0.68], at: [0.66, 0.78, 0.1], fov: 46, ox: 0, oy: 0.1 } },
    { L: { pos: [0.3, 0.9, 6.4], at: [0.25, 0.3, 0], fov: 36, ox: -0.17, oy: 0.06, sun: -0.42 },  // 3 first light on the plain
      P: { pos: [-4.4, 1.0, 4.75], at: [-0.12, 0.3, -0.28], fov: 54, ox: 0, oy: 0.1, sun: -0.12 } },
  ];
  const V = (a) => new Vector3(a[0], a[1], a[2]);
  const pos = new Vector3(), at = new Vector3();
  let mode = "P", vw = 1, vh = 1;

  // the sun's place, from the last stop's camera: SUN rad to the right of where it looks, just above the horizon, far off
  function placeSun() {
    const s = K[3][mode], p0 = V(s.pos), fwd = V(s.at).sub(p0).setY(0).normalize();
    const right = new Vector3(-fwd.z, 0, fwd.x);
    const dir = fwd.multiplyScalar(Math.cos(s.sun)).add(right.multiplyScalar(Math.sin(s.sun))).normalize();
    const far = p0.clone().add(dir.clone().multiplyScalar(380)); far.y = 380 * Math.tan(0.035) + 1.2;
    sunCore.position.copy(far); sunCore.scale.set(26, 26, 1);
    skyGlow.position.copy(far).setY(10); skyGlow.scale.set(520, 260, 1);
    sunLight.position.copy(dir).multiplyScalar(8).setY(1.6); sunLight.target.position.set(0, 0, 0);
    renderer.shadowMap.needsUpdate = true;
  }

  const cGround = new Color(C.NIGHT_2), cPlain = new Color(C.PLAIN);
  function apply(p) {
    const i = Math.min(2, Math.floor(p)), f = sstep(0, 1, p - i), a = K[i][mode], b = K[i + 1][mode];
    camera.fov = MathUtils.lerp(a.fov, b.fov, f);
    camera.setViewOffset(vw, vh, MathUtils.lerp(a.ox, b.ox, f) * vw, MathUtils.lerp(a.oy, b.oy, f) * vh, vw, vh);
    pos.lerpVectors(V(a.pos), V(b.pos), f); at.lerpVectors(V(a.at), V(b.at), f);
    camera.position.copy(pos); camera.lookAt(at);
    const day = sstep(2.3, 2.95, p), roomOp = 1 - sstep(2.12, 2.48, p), pileOp = sstep(2.5, 2.85, p);
    bg.copy(night).lerp(dawn, day);
    scene.fog.color.copy(bg); scene.fog.near = MathUtils.lerp(5, 14, day); scene.fog.far = MathUtils.lerp(22, 140, day);
    ground.material.color.copy(cGround).lerp(cPlain, day);
    for (const m of roomMats) m.opacity = roomOp;
    flameCore.material.opacity = roomOp; flameOuter.material.opacity = 0.55 * roomOp;
    glowMat.opacity = roomOp; haloMat.opacity = roomOp;
    room.visible = roomOp > 0.002;
    lamp.intensity = 1.6 * roomOp;
    M.typed.emissiveIntensity = 1.0 * sstep(1.5, 2.0, p) * roomOp; // the finder's line lights as the volume opens
    for (const m of pileMats) m.opacity = pileOp;
    if (pileOp > 0.002 && !piles.visible) renderer.shadowMap.needsUpdate = true;
    piles.visible = pileOp > 0.002;
    amb.intensity = 0.36 * (1 - day) + 0.25 * day;
    hemi.intensity = 1.5 * day;
    sunLight.intensity = 1.7 * day; sunLight.shadow.intensity = pileOp;
    sunMat.opacity = day; skyMat.opacity = 0.75 * day;
  }

  // ── scroll → p, from the four beat sections' tops ─────────────────────────────────────────────────────────────────
  const beats = [...document.querySelectorAll("[data-beat]")].sort((x, y) => +x.dataset.beat - +y.dataset.beat);
  let tops = [];
  function measure() {
    tops = beats.map((el) => el.getBoundingClientRect().top + scrollY);
    const bar = document.querySelector(".bar"), barH = bar ? bar.getBoundingClientRect().bottom : 0;
    beats.forEach((el, i) => {
      const cap = el.querySelector(".cap"); if (!cap || !K[i]) return;
      const capTop = Math.min(innerHeight, cap.getBoundingClientRect().top - el.getBoundingClientRect().top);
      K[i].P.oy = MathUtils.clamp((innerHeight / 2 - (barH + capTop) / 2) / innerHeight, -0.05, 0.32);
    });
  }
  function target() {
    const y = scrollY;
    for (let i = 0; i < 3; i++) if (y < tops[i + 1]) return MathUtils.clamp(i + (y - tops[i]) / (tops[i + 1] - tops[i]), 0, 3);
    return 3;
  }
  function resize() {
    vw = innerWidth; vh = innerHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    renderer.setSize(vw, vh, false);
    camera.aspect = vw / vh;
    const m = camera.aspect >= 1 ? "L" : "P";
    if (m !== mode) { mode = m; } placeSun();
    measure(); pWant = target(); dirty = true;
  }

  // the incised words: drawn once the page's own Khmer font has loaded (fonts.ready alone resolves at once here: no visible
  // element asks for Noto Serif Khmer, so it is requested by name), then the scene repaints
  const KM = '500 96px "Noto Serif Khmer"';
  (async () => {
    try { await document.fonts.load(KM, WORDS.incised); } catch (e) { /* drawn in the fallback below */ }
    try { await document.fonts.ready; } catch (e) { /* idem */ }
    drawLeaf(true); leafTex.needsUpdate = true;
    root.dataset.incised = document.fonts.check(KM, WORDS.incised) ? "noto-serif-khmer" : "fallback";
    measure(); pWant = target(); dirty = true;
  })();

  let pCur = 0, pWant = 0, frames = 0, last = performance.now(), fps = 0, msSum = 0, msN = 0;
  const hud = debug ? document.body.appendChild(Object.assign(document.createElement("div"), { className: "hud" })) : null;
  let glName = "";
  try { const gl = renderer.getContext(), ext = gl.getExtension("WEBGL_debug_renderer_info"); glName = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); } catch (e) { glName = "?"; }
  // for the screenshot checks: where the leaf, the flame, the piles, the sun and the horizon land on screen, in CSS px
  const _v = new Vector3();
  function rectOf(pts) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const q of pts) { _v.copy(q).project(camera); const x = (_v.x + 1) / 2 * vw, y = (1 - _v.y) / 2 * vh;
      x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    return { x0: Math.round(x0), y0: Math.round(y0), x1: Math.round(x1), y1: Math.round(y1) };
  }
  const corners = (sx, sy, sz, m) => { const out = []; for (const a of [-1, 1]) for (const b of [-1, 1]) for (const c of [-1, 1]) out.push(new Vector3(a * sx, b * sy, c * sz).applyMatrix4(m)); return out; };
  function probe() {
    scene.updateMatrixWorld();
    const fwd = new Vector3(); camera.getWorldDirection(fwd); fwd.setY(0).normalize();
    const horizon = rectOf([camera.position.clone().add(fwd.multiplyScalar(1e5)).setY(0)]).y0;
    const span = 0.3 + 6 * 0.4 + 2 * 0.24, top = 17 * 0.021;
    return { p: +pCur.toFixed(3), mode, leaf: rectOf(corners(LL / 2, LT / 2, LWID / 2, leaf.matrixWorld)),
             flame: rectOf([new Vector3().copy(FLAME).applyMatrix4(lampG.matrixWorld)]),
             piles: rectOf([[-span / 2, 0, 0], [span / 2, 0, 0], [-span / 2, top, 0], [span / 2, top, 0]].map((a) => new Vector3(a[0], a[1], a[2]))),
             sun: rectOf([sunCore.position]), horizon, viewport: [vw, vh] };
  }
  window.__scene = { gl: glName, p: () => pCur, probe, stats: () => ({ fps, ms: msN ? msSum / msN : 0, frames: msN, calls: renderer.info.render.calls, tris: renderer.info.render.triangles }) };
  addEventListener("resize", resize);
  addEventListener("scroll", () => { pWant = target(); }, { passive: true });
  addEventListener("load", () => { measure(); pWant = target(); dirty = true; });
  resize(); pWant = pCur = target();
  root.classList.add("live");
  function frame(t) {
    if (!document.hidden) {
      const d = pWant - pCur;
      if (snap && d !== 0) { pCur = pWant; dirty = true; }
      else if (Math.abs(d) > 1e-4) { pCur += d * 0.16; dirty = true; } else if (pCur !== pWant) { pCur = pWant; dirty = true; }
      if (dirty) {
        const t0 = performance.now();
        apply(pCur); renderer.render(scene, camera); dirty = false; frames++;
        msSum += performance.now() - t0; msN++;
      }
      if (t - last > 500) {
        fps = Math.round((frames * 1000) / (t - last)); frames = 0; last = t;
        if (hud) hud.textContent = "p " + pCur.toFixed(2) + " · " + fps + " fps · " + (msN ? (msSum / msN).toFixed(2) : "–") + " ms/frame · " +
          renderer.info.render.calls + " calls · " + renderer.info.render.triangles + " tris · dpr " + renderer.getPixelRatio() + " · " + glName;
      }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
