#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');

const ROOT = path.resolve(__dirname, '..');
const OUT_DIR = path.join(ROOT, 'release-assets');

const ALL_THEMES = [
  '01-kyoto-pixel-rain.json',
  '02-citypop-highway.json',
  '03-nordic-hearth.json',
  '04-retro-phosphor-crt.json',
  '05-braun-te-field.json',
  '06-liquid-silk.json',
  '07-iceland-aurora.json',
  '08-topo-contour.json',
  '09-halftone-dawn.json',
  '10-espresso-film.json',
  '11-linen-daylight.json',
  '12-hokusai-great-wave.json',
  '13-monet-water-lilies.json',
  '14-song-dynasty-ink.json',
  '15-james-webb-nebula.json',
];

const LITE_THEMES = [
  '01-kyoto-pixel-rain.json',
  '02-citypop-highway.json',
  '03-nordic-hearth.json',
  '04-retro-phosphor-crt.json',
  '05-braun-te-field.json',
  '10-espresso-film.json',
  '11-linen-daylight.json',
];

const SKILL_FILES = [
  'skills/theme-craft/SKILL.md',
  'skills/theme-craft/scripts/compose_theme.py',
  'skills/theme-craft/scripts/generate_procedural.py',
];

const CORE_FILES = [
  'plugin.json',
  'README.md',
  'assets/logo.svg',
  ...SKILL_FILES,
];

const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let i = 0; i < 256; i += 1) {
    let c = i;
    for (let k = 0; k < 8; k += 1) {
      c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    }
    table[i] = c >>> 0;
  }
  return table;
})();

function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i += 1) {
    c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function buildZip(relPaths, outPath) {
  const localParts = [];
  const centralParts = [];
  let offset = 0;

  for (const rel of relPaths) {
    const abs = path.join(ROOT, ...rel.split('/'));
    if (!fs.existsSync(abs)) {
      throw new Error(`Missing file for archive: ${rel}`);
    }
    const raw = fs.readFileSync(abs);
    const nameBuf = Buffer.from(rel.replace(/\\/g, '/'), 'utf8');
    const crc = crc32(raw);

    // WebP files are already compressed; store when deflate doesn't shrink.
    const deflated = zlib.deflateRawSync(raw, { level: 6 });
    const useDeflate = deflated.length < raw.length;
    const compData = useDeflate ? deflated : raw;
    const method = useDeflate ? 8 : 0;

    const lh = Buffer.alloc(30);
    lh.writeUInt32LE(0x04034b50, 0);
    lh.writeUInt16LE(20, 4);
    lh.writeUInt16LE(0x0800, 6); // UTF-8 filename flag
    lh.writeUInt16LE(method, 8);
    lh.writeUInt16LE(0, 10);
    lh.writeUInt16LE(0x5421, 12);
    lh.writeUInt32LE(crc, 14);
    lh.writeUInt32LE(compData.length, 18);
    lh.writeUInt32LE(raw.length, 22);
    lh.writeUInt16LE(nameBuf.length, 26);
    lh.writeUInt16LE(0, 28);
    localParts.push(lh, nameBuf, compData);

    const ch = Buffer.alloc(46);
    ch.writeUInt32LE(0x02014b50, 0);
    ch.writeUInt16LE(20, 4);
    ch.writeUInt16LE(20, 6);
    ch.writeUInt16LE(0x0800, 8);
    ch.writeUInt16LE(method, 10);
    ch.writeUInt16LE(0, 12);
    ch.writeUInt16LE(0x5421, 14);
    ch.writeUInt32LE(crc, 16);
    ch.writeUInt32LE(compData.length, 20);
    ch.writeUInt32LE(raw.length, 24);
    ch.writeUInt16LE(nameBuf.length, 28);
    ch.writeUInt16LE(0, 30);
    ch.writeUInt16LE(0, 32);
    ch.writeUInt16LE(0, 34);
    ch.writeUInt16LE(0, 36);
    ch.writeUInt32LE(0, 38);
    ch.writeUInt32LE(offset, 42);
    centralParts.push(ch, nameBuf);

    offset += lh.length + nameBuf.length + compData.length;
  }

  const centralBuf = Buffer.concat(centralParts);
  const eocd = Buffer.alloc(22);
  eocd.writeUInt32LE(0x06054b50, 0);
  eocd.writeUInt16LE(0, 4);
  eocd.writeUInt16LE(0, 6);
  eocd.writeUInt16LE(relPaths.length, 8);
  eocd.writeUInt16LE(relPaths.length, 10);
  eocd.writeUInt32LE(centralBuf.length, 12);
  eocd.writeUInt32LE(offset, 16);
  eocd.writeUInt16LE(0, 20);

  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, Buffer.concat([...localParts, centralBuf, eocd]));
  const sz = fs.statSync(outPath).size;
  const label = sz >= 1024 * 1024 ? `${(sz / (1024 * 1024)).toFixed(2)} MB` : `${(sz / 1024).toFixed(1)} KB`;
  console.log(`Built ${path.basename(outPath)} (${relPaths.length} files, ${label})`);
}

function collectThemeFiles(themeFiles) {
  const files = new Set(CORE_FILES);
  for (const tf of themeFiles) {
    const rel = `themes/${tf}`;
    files.add(rel);
    const parsed = JSON.parse(fs.readFileSync(path.join(ROOT, 'themes', tf), 'utf8'));
    for (const cfg of Object.values(parsed.wallpapers || {})) {
      if (cfg && cfg.src) files.add(cfg.src);
    }
  }
  return Array.from(files).sort();
}

buildZip(collectThemeFiles(LITE_THEMES), path.join(OUT_DIR, 'antigravity-theme-craft-lite.zip'));
buildZip(collectThemeFiles(ALL_THEMES), path.join(OUT_DIR, 'antigravity-theme-craft-full.zip'));
buildZip(SKILL_FILES.slice().sort(), path.join(OUT_DIR, 'antigravity-theme-craft-skill-only.zip'));
