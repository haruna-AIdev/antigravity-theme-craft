/**
 * True Mathematical Anisotropic Iridescent Satin Silk Shader (Zero SVG!).
 * Renders 144 mathematically periodic frames (20 fps, 7.2s calm continuous glide)
 * at crisp 1280x720 HD into raw RGB binary streams for Pillow to pack into
 * q=98 animated WebP (ZERO macroblocking, rich sculptural Apple-grade silk).
 */

import fs from "node:fs";
import path from "node:path";

const outDir = process.argv[2];
if (!outDir) {
  console.error("Usage: node render_liquid_silk.mjs <out_dir>");
  process.exit(1);
}
fs.mkdirSync(outDir, { recursive: true });

const W = 1280;
const H = 720;
const N = 144; // 20 fps (50ms/frame) -> 7.2s serene seamless continuous loop

function smoothstep(edge0, edge1, x) {
  const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

// 4x4 static spatial Bayer matrix (zero temporal flicker, kills 8-bit pastel banding)
const BAYER4 = new Float32Array([
  0, 8, 2, 10,
  12, 4, 14, 6,
  3, 11, 1, 9,
  15, 7, 13, 5,
]).map((v) => (v / 16.0 - 0.5) * 0.9);

// Precompute reading-well veil (Grammar A) & Home soft vertical fade
const bgR = 244, bgG = 247, bgB = 252; // #F4F7FC
const chatVeil = new Float32Array(W * H);
const homeFade = new Float32Array(W * H);

for (let y = 0; y < H; y++) {
  const ny = y / (H - 1);
  // Keep upper silk rich & sculptural above the Home greeting pill, melting smoothly into #F4F7FC
  const hf = 1.0 - smoothstep(0.36, 0.74, ny);
  const botBoost = ny > 0.80 ? 0.05 * smoothstep(0.80, 1.0, ny) : 0.0;
  for (let x = 0; x < W; x++) {
    const nx = x / (W - 1);
    let k = 1.0;
    if (nx <= 0.12) k = 0.0;
    else if (nx < 0.25) k = smoothstep(0.12, 0.25, nx);
    else if (nx <= 0.75) k = 1.0;
    else if (nx < 0.88) k = 1.0 - smoothstep(0.75, 0.88, nx);
    else k = 0.0;
    // Outer margins reveal 66% crisp luminous satin silk; center reading well whispers 8% continuity
    chatVeil[y * W + x] = Math.min(0.95, 0.34 + (0.92 - 0.34) * k + botBoost);
    homeFade[y * W + x] = hf;
  }
}

const nxArr = new Float32Array(W);
for (let x = 0; x < W; x++) nxArr[x] = x / W;
const nyArr = new Float32Array(H);
for (let y = 0; y < H; y++) nyArr[y] = y / H;

const homeFd = fs.openSync(path.join(outDir, "silk_home.rgb"), "w");
const chatFd = fs.openSync(path.join(outDir, "silk_chat.rgb"), "w");
const homeFrame = Buffer.allocUnsafe(W * H * 3);
const chatFrame = Buffer.allocUnsafe(W * H * 3);

// Richer Apple VisionOS / Sequoia optical silk spectrum:
// Glacier cyan (#64C4FA) <-> Sapphire-iris (#8B9DFB) <-> Soft opal rose (#E3ADF7)
const c1R = 100, c1G = 196, c1B = 250;
const c2R = 140, c2G = 158, c2B = 251;
const c3R = 228, c3G = 176, c3B = 247;

const t0 = Date.now();
for (let f = 0; f < N; f++) {
  const theta = (2.0 * Math.PI * f) / N;
  const sT = Math.sin(theta);
  const cT = Math.cos(theta);

  let pOff = 0;
  for (let y = 0; y < H; y++) {
    const ny = nyArr[y];
    const by = (y & 3) << 2;
    const rowOff = y * W;
    const pyBase = ny * 2.05;
    const pxY = ny * 0.82;

    for (let x = 0; x < W; x++) {
      const nx = nxArr[x];

      // Sculptural diagonal satin pleats
      const px = nx * 2.35 + pxY;
      const py = pyBase - nx * 0.68;

      // Single-speed 7.2s continuous glide + ultra-gentle organic warp (zero frantic churning, zero pause!)
      const w1 = Math.sin(px * 1.55 + 0.45 * sT) * Math.cos(py * 1.35 - 0.45 * cT);
      const w2 = Math.sin(py * 2.15 - px * 1.05 + 0.55 * cT + 1.15 * w1);

      // Smooth 1x travelling silk wave phase over 7.2s (slow, hypnotic, continuous flow)
      const phase = px * 1.85 + py * 1.25 - theta + 1.45 * w2;
      const fold = 0.5 + 0.5 * Math.sin(phase);
      const crestSin = Math.sin(phase * 0.5 + 0.85);
      const crest = crestSin > 0 ? Math.pow(crestSin, 4.5) : 0;
      const ribBase = 1.0 - Math.abs(Math.cos(phase * 0.5)) * 1.35;
      const ribbon = ribBase > 0 ? ribBase * ribBase : 0;

      // Slow drifting iridescent thin-film hue shift
      const hueMix = 0.5 + 0.5 * Math.sin(nx * 2.55 - ny * 1.25 + 0.85 * w1 - 0.55 * theta);

      let r, g, b;
      if (hueMix < 0.58) {
        const t = hueMix / 0.58;
        r = c1R + (c2R - c1R) * t;
        g = c1G + (c2G - c1G) * t;
        b = c1B + (c2B - c1B) * t;
      } else {
        const t = (hueMix - 0.58) / 0.42;
        r = c2R + (c3R - c2R) * t;
        g = c2G + (c3G - c2G) * t;
        b = c2B + (c3B - c2B) * t;
      }

      // Rich sculptural satin valleys + crisp sunlit pearlescent silk crests
      const shade = 0.78 + 0.22 * fold;
      const spec = Math.min(0.82, crest * 0.60 + ribbon * 0.26);
      r = r * shade + (255 - r * shade) * spec;
      g = g * shade + (255 - g * shade) * spec;
      b = b * shade + (255 - b * shade) * spec;

      const idx = rowOff + x;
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

fs.closeSync(homeFd);
fs.closeSync(chatFd);
console.log(`Rendered ${N} HD sculptural optical silk frames (${W}x${H}, 7.2s continuous glide) in ${((Date.now() - t0) / 1000).toFixed(2)}s`);
