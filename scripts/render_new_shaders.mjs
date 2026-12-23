/**
 * HD 1280x720 Mathematical Shader Renderer for Themes 07, 08, 09 (Zero SVG!).
 *   - aurora   (07 Iceland Aurora,       Dark  #091019, 120f @ 50ms = 6.0s calm glide)
 *   - topo     (08 Swiss Topo Contour,   Dark  #0D1318, 120f @ 50ms = 6.0s slow drift)
 *   - halftone (09 Bauhaus Halftone Dawn,Light #F7F3EB, 120f @ 50ms = 6.0s slow breath)
 *
 * All shaders include static 4x4 spatial Bayer dithering to eliminate 8-bit gradient
 * banding and pack cleanly at q=96..98 WebP with ZERO VP8 macroblocking.
 *
 * Usage: node scripts/render_new_shaders.mjs <aurora|topo|halftone> <out_dir>
 */

import fs from "node:fs";
import path from "node:path";

const kind = process.argv[2];
const outDir = process.argv[3];
if (!kind || !outDir || !["aurora", "topo", "halftone"].includes(kind)) {
  console.error("Usage: node render_new_shaders.mjs <aurora|topo|halftone> <out_dir>");
  process.exit(1);
}
fs.mkdirSync(outDir, { recursive: true });

const W = kind === "aurora" ? 1280 : 960;
const H = kind === "aurora" ? 720 : 540;
const N = kind === "aurora" ? 120 : (kind === "halftone" ? 72 : 84);

function smoothstep(e0, e1, x) {
  const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
}

const BAYER4 = new Float32Array([
  0, 8, 2, 10,
  12, 4, 14, 6,
  3, 11, 1, 9,
  15, 7, 13, 5,
]).map((v) => (v / 16.0 - 0.5) * 0.9);

const nxArr = new Float32Array(W);
for (let x = 0; x < W; x++) nxArr[x] = x / W;
const nyArr = new Float32Array(H);
for (let y = 0; y < H; y++) nyArr[y] = y / H;

function buildMasks(veilCenter, veilEdge, homeStart, homeEnd) {
  const chatVeil = new Float32Array(W * H);
  const homeFade = new Float32Array(W * H);
  for (let y = 0; y < H; y++) {
    const ny = y / (H - 1);
    const hf = 1.0 - smoothstep(homeStart, homeEnd, ny);
    const botBoost = ny > 0.80 ? 0.05 * smoothstep(0.80, 1.0, ny) : 0.0;
    for (let x = 0; x < W; x++) {
      const nx = x / (W - 1);
      let k = 1.0;
      if (nx <= 0.12) k = 0.0;
      else if (nx < 0.25) k = smoothstep(0.12, 0.25, nx);
      else if (nx <= 0.75) k = 1.0;
      else if (nx < 0.88) k = 1.0 - smoothstep(0.75, 0.88, nx);
      else k = 0.0;
      chatVeil[y * W + x] = Math.min(0.96, veilEdge + (veilCenter - veilEdge) * k + botBoost);
      homeFade[y * W + x] = hf;
    }
  }
  return { chatVeil, homeFade };
}

const homeFd = fs.openSync(path.join(outDir, `${kind}_home.rgb`), "w");
const chatFd = fs.openSync(path.join(outDir, `${kind}_chat.rgb`), "w");
const homeFrame = Buffer.allocUnsafe(W * H * 3);
const chatFrame = Buffer.allocUnsafe(W * H * 3);

const t0 = Date.now();

if (kind === "aurora") {
  // 07 · ICELAND AURORA (Dark #091019)
  const bgR = 9, bgG = 16, bgB = 25;
  const { chatVeil, homeFade } = buildMasks(0.925, 0.30, 0.36, 0.78);

  // Subtle deterministic star map in upper Arctic sky
  const starMap = new Float32Array(W * H);
  let seed = 70707;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  for (let i = 0; i < 160; i++) {
    const sx = Math.floor(rand() * (W - 4)) + 2;
    const sy = Math.floor(rand() * (H * 0.65)) + 2;
    const br = 0.4 + rand() * 0.6;
    starMap[sy * W + sx] = br;
  }

  for (let f = 0; f < N; f++) {
    const theta = (2.0 * Math.PI * f) / N;
    const sT = Math.sin(theta);
    const cT = Math.cos(theta);
    let pOff = 0;

    for (let y = 0; y < H; y++) {
      const ny = nyArr[y];
      const by = (y & 3) << 2;
      const rowOff = y * W;
      // Subtle deep fjord-blue sky base gradient
      const skyBase = 1.0 - ny * 0.55;
      const baseR = bgR + 4 * skyBase;
      const baseG = bgG + 10 * skyBase;
      const baseB = bgB + 22 * skyBase;

      for (let x = 0; x < W; x++) {
        const nx = nxArr[x];

        // Undulating vertical polar curtain ribbons (2 layered ribbons flowing slowly!)
        const wave1 = 0.32 + 0.14 * Math.sin(nx * 4.2 - theta + 0.6 * Math.cos(nx * 2.1 + 0.5 * sT));
        const wave2 = 0.46 + 0.16 * Math.sin(nx * 3.1 + theta + 1.4 + 0.5 * Math.sin(nx * 5.2 - 0.5 * cT));

        // Vertical aurora rays (high-altitude shimmer fading upward, crisp glowing bottom curtain edge)
        const d1 = ny - wave1;
        const cur1 = d1 < 0 ? Math.exp(d1 * 5.2) : Math.exp(-d1 * 16.0);
        const ray1 = 0.62 + 0.38 * Math.sin(nx * 26.0 + 2.4 * Math.sin(nx * 4.5 - theta) + 0.8 * sT);

        const d2 = ny - wave2;
        const cur2 = d2 < 0 ? Math.exp(d2 * 4.4) : Math.exp(-d2 * 13.0);
        const ray2 = 0.65 + 0.35 * Math.cos(nx * 20.0 - 2.0 * Math.sin(nx * 3.4 + theta) - 0.7 * cT);

        const intensity1 = cur1 * ray1 * (0.72 + 0.28 * Math.sin(nx * 3.0 + theta));
        const intensity2 = cur2 * ray2 * (0.65 + 0.35 * Math.cos(nx * 2.5 - theta));

        // Altitude spectral transition: bright glacial emerald/cyan at lower edge -> polar violet higher up!
        const alt1 = smoothstep(0.02, -0.30, d1);
        const a1R = 32 * (1 - alt1) + 148 * alt1;
        const a1G = 226 * (1 - alt1) + 114 * alt1;
        const a1B = 178 * (1 - alt1) + 244 * alt1;

        const alt2 = smoothstep(0.02, -0.34, d2);
        const a2R = 28 * (1 - alt2) + 96 * alt2;
        const a2G = 204 * (1 - alt2) + 142 * alt2;
        const a2B = 224 * (1 - alt2) + 252 * alt2;

        const idx = rowOff + x;
        const st = starMap[idx];
        const tw = st > 0 ? st * (0.55 + 0.45 * Math.sin(theta * 2.0 + (x + y) * 0.13)) * 175 : 0;

        let r = baseR + a1R * intensity1 * 0.78 + a2R * intensity2 * 0.56 + tw;
        let g = baseG + a1G * intensity1 * 0.78 + a2G * intensity2 * 0.56 + tw * 0.96;
        let b = baseB + a1B * intensity1 * 0.78 + a2B * intensity2 * 0.56 + tw * 1.05;

        const d = BAYER4[by | (x & 3)];
        const hf = homeFade[idx];
        let hr = bgR + (r - bgR) * hf + d;
        let hg = bgG + (g - bgG) * hf + d;
        let hb = bgB + (b - bgB) * hf + d;
        homeFrame[pOff] = hr < 0 ? 0 : hr > 255 ? 255 : (hr + 0.5) | 0;
        homeFrame[pOff + 1] = hg < 0 ? 0 : hg > 255 ? 255 : (hg + 0.5) | 0;
        homeFrame[pOff + 2] = hb < 0 ? 0 : hb > 255 ? 255 : (hb + 0.5) | 0;

        const cv = chatVeil[idx];
        const keep = 1.0 - cv;
        let cr = bgR * cv + r * keep + d;
        let cg = bgG * cv + g * keep + d;
        let cb = bgB * cv + b * keep + d;
        chatFrame[pOff] = cr < 0 ? 0 : cr > 255 ? 255 : (cr + 0.5) | 0;
        chatFrame[pOff + 1] = cg < 0 ? 0 : cg > 255 ? 255 : (cg + 0.5) | 0;
        chatFrame[pOff + 2] = cb < 0 ? 0 : cb > 255 ? 255 : (cb + 0.5) | 0;
        pOff += 3;
      }
    }
    fs.writeSync(homeFd, homeFrame);
    fs.writeSync(chatFd, chatFrame);
  }
} else if (kind === "topo") {
  // 08 · SWISS TOPO CONTOUR (Dark #0D1318 — crisp analytical anti-aliased alpine isolines!)
  const bgR = 13, bgG = 19, bgB = 24;
  const { chatVeil, homeFade } = buildMasks(0.935, 0.24, 0.42, 0.78);

  // Analytical elevation field & spatial gradient for uniform anti-aliased contour line width!
  const aspect = W / H;
  const K_MINOR = 14.0; // contour density

  for (let f = 0; f < N; f++) {
    const theta = (2.0 * Math.PI * f) / N;
    const sT = Math.sin(theta) * 0.42;
    const cT = Math.cos(theta) * 0.42;
    let pOff = 0;

    for (let y = 0; y < H; y++) {
      const v = nyArr[y] * 3.1;
      const by = (y & 3) << 2;
      const rowOff = y * W;

      for (let x = 0; x < W; x++) {
        const u = nxArr[x] * 3.1 * aspect;

        // Smooth multi-peak Swiss alpine heightfield gently breathing over 6.0s
        const a1 = u * 0.95 + sT;
        const b1 = v * 1.15 - cT;
        const a2 = u * 0.52 - v * 0.78 + cT * 0.8;
        const b2 = u * 0.68 + v * 0.62 - sT * 0.8;

        const z =
          0.52 * Math.sin(a1) * Math.cos(b1) +
          0.34 * Math.cos(a2) * Math.sin(b2) +
          0.22 * Math.sin(u * 1.45 + v * 0.85 + sT * 0.7) +
          0.14 * Math.cos(v * 1.75 - u * 0.65 - cT * 0.6);

        // Analytical partial derivatives dz/du, dz/dv -> pixel-space gradient magnitude
        const dzdu =
          0.52 * 0.95 * Math.cos(a1) * Math.cos(b1) +
          0.34 * (-0.52 * Math.sin(a2) * Math.sin(b2) + 0.68 * Math.cos(a2) * Math.cos(b2)) +
          0.22 * 1.45 * Math.cos(u * 1.45 + v * 0.85 + sT * 0.7) +
          0.14 * 0.65 * Math.sin(v * 1.75 - u * 0.65 - cT * 0.6);
        const dzdv =
          -0.52 * 1.15 * Math.sin(a1) * Math.sin(b1) +
          0.34 * (0.78 * Math.sin(a2) * Math.sin(b2) + 0.62 * Math.cos(a2) * Math.cos(b2)) +
          0.22 * 0.85 * Math.cos(u * 1.45 + v * 0.85 + sT * 0.7) -
          0.14 * 1.75 * Math.sin(v * 1.75 - u * 0.65 - cT * 0.6);

        const pxScale = (3.1 * aspect) / W;
        const gradPx = Math.hypot(dzdu * pxScale, dzdv * (3.1 / H)) + 1e-6;

        // Signed distance in pixels to nearest contour line!
        const scaled = z * K_MINOR;
        const frac = scaled - Math.round(scaled);
        const distPx = Math.abs(frac) / (gradPx * K_MINOR);

        // Every 4th contour is a luminous Swiss amber-gold index line; others are crisp sage-teal
        const levelIdx = Math.round(scaled);
        const isMajor = ((levelIdx % 4) + 4) % 4 === 0;
        const lineW = isMajor ? 1.25 : 0.85;
        const lineAlpha = 1.0 - smoothstep(lineW * 0.45, lineW + 0.95, distPx);

        // Subtle topographic hypsometric elevation tint on dark slate base
        const elev = Math.max(0, Math.min(1, 0.5 + z * 0.48));
        let r = bgR + elev * 10;
        let g = bgG + elev * 18;
        let b = bgB + elev * 20;

        if (lineAlpha > 0.001) {
          if (isMajor) {
            // Swiss alpine index contour: warm gold #DFA45C
            const a = lineAlpha * 0.78;
            r = r * (1 - a) + 223 * a;
            g = g * (1 - a) + 164 * a;
            b = b * (1 - a) + 92 * a;
          } else {
            // Minor contour: crisp slate-emerald #58A4A6
            const a = lineAlpha * 0.46;
            r = r * (1 - a) + 88 * a;
            g = g * (1 - a) + 164 * a;
            b = b * (1 - a) + 166 * a;
          }
        }

        const idx = rowOff + x;
        const hf = homeFade[idx];
        let hr = bgR + (r - bgR) * hf;
        let hg = bgG + (g - bgG) * hf;
        let hb = bgB + (b - bgB) * hf;
        homeFrame[pOff] = hr < 0 ? 0 : hr > 255 ? 255 : (hr + 0.5) | 0;
        homeFrame[pOff + 1] = hg < 0 ? 0 : hg > 255 ? 255 : (hg + 0.5) | 0;
        homeFrame[pOff + 2] = hb < 0 ? 0 : hb > 255 ? 255 : (hb + 0.5) | 0;

        const cv = chatVeil[idx];
        const keep = 1.0 - cv;
        let cr = bgR * cv + r * keep;
        let cg = bgG * cv + g * keep;
        let cb = bgB * cv + b * keep;
        chatFrame[pOff] = cr < 0 ? 0 : cr > 255 ? 255 : (cr + 0.5) | 0;
        chatFrame[pOff + 1] = cg < 0 ? 0 : cg > 255 ? 255 : (cg + 0.5) | 0;
        chatFrame[pOff + 2] = cb < 0 ? 0 : cb > 255 ? 255 : (cb + 0.5) | 0;
        pOff += 3;
      }
    }
    fs.writeSync(homeFd, homeFrame);
    fs.writeSync(chatFd, chatFrame);
  }
} else if (kind === "halftone") {
  // 09 · BAUHAUS HALFTONE DAWN (Light #F7F3EB — kinetic Risograph sunrise dot matrix!)
  const bgR = 247, bgG = 243, bgB = 235;
  const { chatVeil, homeFade } = buildMasks(0.935, 0.34, 0.42, 0.78);
  const CELL = 18; // Bold Bauhaus Risograph poster dot spacing (crisp edges, compact <3MiB WebP)
  const HALF = CELL * 0.5;

  for (let f = 0; f < N; f++) {
    const theta = (2.0 * Math.PI * f) / N;
    const sT = Math.sin(theta);
    const cT = Math.cos(theta);
    let pOff = 0;

    for (let y = 0; y < H; y++) {
      const ny = nyArr[y];
      const by = (y & 3) << 2;
      const rowOff = y * W;
      const cellY = Math.floor(y / CELL);
      const cy = cellY * CELL + HALF;
      const dy = y - cy;
      const cny = cy / H;

      for (let x = 0; x < W; x++) {
        const nx = nxArr[x];
        const cellX = Math.floor(x / CELL);
        const cx = cellX * CELL + HALF;
        const dx = x - cx;
        const cnx = cx / W;

        // Soft warm cotton-paper sunrise wash behind dots
        const sunDist = Math.hypot((nx - 0.5) * 1.4, (ny - 0.24) * 1.6);
        const wash = Math.max(0, 1.0 - sunDist * 0.85);
        let r = bgR + wash * 6;
        let g = bgG - wash * 6;
        let b = bgB - wash * 18;

        // Slow kinetic Risograph sunrise field evaluated at cell center
        const radial = Math.hypot((cnx - 0.5) * 1.35, (cny - 0.22) * 1.55);
        const wave = 0.5 + 0.5 * Math.sin(radial * 7.5 - theta + 0.45 * Math.sin(cnx * 4.5 + 0.5 * cT));
        const density = Math.max(0.08, Math.min(0.95, (1.0 - radial * 0.55) * 0.68 + wave * 0.34));
        const dotR = density * (CELL * 0.39);

        // Crisp anti-aliased circle coverage
        const dist = Math.hypot(dx, dy);
        const dotA = 1.0 - smoothstep(dotR - 0.8, dotR + 0.8, dist);

        if (dotA > 0.001) {
          // Bauhaus print spectrum: Vermilion (#E05636) -> Warm Apricot (#EAA23C) -> Cobalt (#3868A8)
          const mixT = Math.max(0, Math.min(1, radial * 0.85 + 0.12 * sT));
          let dr, dg, db;
          if (mixT < 0.50) {
            const t = mixT / 0.50;
            dr = 224 + (234 - 224) * t;
            dg = 86 + (162 - 86) * t;
            db = 54 + (60 - 54) * t;
          } else {
            const t = (mixT - 0.50) / 0.50;
            dr = 234 + (56 - 234) * t;
            dg = 162 + (104 - 162) * t;
            db = 60 + (168 - 60) * t;
          }
          const a = dotA * 0.72;
          r = r * (1 - a) + dr * a;
          g = g * (1 - a) + dg * a;
          b = b * (1 - a) + db * a;
        }

        const idx = rowOff + x;
        const hf = homeFade[idx];
        let hr = bgR + (r - bgR) * hf;
        let hg = bgG + (g - bgG) * hf;
        let hb = bgB + (b - bgB) * hf;
        homeFrame[pOff] = hr < 0 ? 0 : hr > 255 ? 255 : (hr + 0.5) | 0;
        homeFrame[pOff + 1] = hg < 0 ? 0 : hg > 255 ? 255 : (hg + 0.5) | 0;
        homeFrame[pOff + 2] = hb < 0 ? 0 : hb > 255 ? 255 : (hb + 0.5) | 0;

        const cv = chatVeil[idx];
        const keep = 1.0 - cv;
        let cr = bgR * cv + r * keep;
        let cg = bgG * cv + g * keep;
        let cb = bgB * cv + b * keep;
        chatFrame[pOff] = cr < 0 ? 0 : cr > 255 ? 255 : (cr + 0.5) | 0;
        chatFrame[pOff + 1] = cg < 0 ? 0 : cg > 255 ? 255 : (cg + 0.5) | 0;
        chatFrame[pOff + 2] = cb < 0 ? 0 : cb > 255 ? 255 : (cb + 0.5) | 0;
        pOff += 3;
      }
    }
    fs.writeSync(homeFd, homeFrame);
    fs.writeSync(chatFd, chatFrame);
  }
}

fs.closeSync(homeFd);
fs.closeSync(chatFd);
console.log(`Rendered ${N} HD frames (${W}x${H}) for [${kind}] in ${((Date.now() - t0) / 1000).toFixed(2)}s`);
