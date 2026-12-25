#!/usr/bin/env node
'use strict';

const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const zlib = require('node:zlib');

const PLUGIN_ID = 'antigravity-theme-craft';
const DISPLAY_NAME = 'Antigravity Theme Craft';
const DEFAULT_REPO = 'haruna-AIdev/antigravity-theme-craft';
const DEFAULT_REF = 'main';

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

// Curated Lite starter pack (~650 KB total!): 5 Dark + 2 Light crisp animated themes + full theme-craft skill.
const LITE_THEMES = [
  '01-kyoto-pixel-rain.json',
  '02-citypop-highway.json',
  '03-nordic-hearth.json',
  '04-retro-phosphor-crt.json',
  '05-braun-te-field.json',
  '10-espresso-film.json',
  '11-linen-daylight.json',
];

const BUILTIN_THEME_SET = new Set(ALL_THEMES);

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

function printUsage() {
  console.log(
    [
      'Antigravity Theme Craft - Safe, zero-build cross-platform plugin installer',
      '',
      'Usage:',
      '  node scripts/install.cjs [options]',
      `  curl -fsSL https://raw.githubusercontent.com/${DEFAULT_REPO}/${DEFAULT_REF}/scripts/install.cjs | node - --from-github`,
      '',
      'Options:',
      '  --from-github       Download directly from GitHub (skips docs/screenshots & source archives)',
      '  --lite              Install Lite Starter Pack (~650 KB: 7 crisp animated themes + full crafting skill)',
      '  --skill-only        Install only the theme-craft crafting skill (~45 KB, zero built-in themes)',
      `  --ref <branch/tag>  Git branch or tag for --from-github (default: ${DEFAULT_REF})`,
      `  --target <dir>      Target directory (default: ~/.gemini/config/plugins/${PLUGIN_ID})`,
      '  --clean-legacy      Remove sibling ~/.gemini/config/plugins/theme-lab if present',
      '  -h, --help          Show this help message',
      '',
      'Upgrade safety:',
      '  Re-running this installer NEVER deletes your custom themes or wallpaper assets in themes/ or assets/.',
    ].join('\n'),
  );
}

function parseArgs(argv) {
  const opts = {
    fromGitHub: false,
    lite: false,
    skillOnly: false,
    ref: DEFAULT_REF,
    target: path.join(os.homedir(), '.gemini', 'config', 'plugins', PLUGIN_ID),
    cleanLegacy: false,
    help: false,
  };
  let targetSpecified = false;

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--help' || arg === '-h') {
      opts.help = true;
    } else if (arg === '--from-github') {
      opts.fromGitHub = true;
    } else if (arg === '--lite') {
      opts.lite = true;
    } else if (arg === '--skill-only') {
      opts.skillOnly = true;
    } else if (arg === '--clean-legacy') {
      opts.cleanLegacy = true;
    } else if (arg === '--ref' || arg === '--target') {
      const next = argv[i + 1];
      if (!next || next.startsWith('-')) {
        throw new Error(`Missing value after ${arg}`);
      }
      if (arg === '--ref') opts.ref = next;
      if (arg === '--target') {
        opts.target = path.resolve(next);
        targetSpecified = true;
      }
      i += 1;
    } else {
      throw new Error(`Unknown option: ${arg}`);
    }
  }

  if (opts.lite && opts.skillOnly) {
    throw new Error('Cannot combine --lite and --skill-only; pick one.');
  }
  if (opts.skillOnly && !targetSpecified) {
    opts.target = path.join(os.homedir(), '.gemini', 'config', 'skills', 'theme-craft');
  }
  return opts;
}

function findLocalRepoRoot(selectedThemes, skillOnly) {
  if (typeof __filename !== 'string' || __filename.startsWith('[') || !fs.existsSync(__filename)) {
    return null;
  }
  const candidate = path.resolve(path.dirname(__filename), '..');
  const hasSkill = SKILL_FILES.every((f) => fs.existsSync(path.join(candidate, ...f.split('/'))));
  if (!hasSkill) return null;
  if (skillOnly) return candidate;
  const ok =
    fs.existsSync(path.join(candidate, 'plugin.json')) &&
    selectedThemes.every((t) => fs.existsSync(path.join(candidate, 'themes', t)));
  return ok ? candidate : null;
}

async function downloadBuffer(url, timeoutMs = 45000) {
  let fetchError = null;
  if (typeof globalThis.fetch === 'function') {
    try {
      const init =
        typeof AbortSignal !== 'undefined' && typeof AbortSignal.timeout === 'function'
          ? { signal: AbortSignal.timeout(timeoutMs), redirect: 'follow' }
          : { redirect: 'follow' };
      const res = await globalThis.fetch(url, init);
      if (!res.ok) {
        const err = new Error(`HTTP ${res.status} downloading ${url}`);
        err.isHttp = true;
        throw err;
      }
      return Buffer.from(await res.arrayBuffer());
    } catch (err) {
      if (err && err.isHttp) throw err;
      fetchError = err;
    }
  }

  const curlBin = process.platform === 'win32' ? 'curl.exe' : 'curl';
  try {
    return execFileSync(curlBin, ['-fsSL', '--max-time', String(Math.ceil(timeoutMs / 1000)), url], {
      encoding: null,
      stdio: ['ignore', 'pipe', 'pipe'],
      maxBuffer: 120 * 1024 * 1024,
    });
  } catch (curlErr) {
    const fMsg = fetchError ? fetchError.message : 'fetch unavailable';
    const cMsg = curlErr && curlErr.stderr ? String(curlErr.stderr).trim() : curlErr.message;
    throw new Error(`Failed to download ${url} (fetch: ${fMsg}; curl: ${cMsg})`);
  }
}

function extractZipBuffer(buf, destDir) {
  let eocd = -1;
  const minOffset = Math.max(0, buf.length - 65557);
  for (let i = buf.length - 22; i >= minOffset; i -= 1) {
    if (buf.readUInt32LE(i) === 0x06054b50) {
      eocd = i;
      break;
    }
  }
  if (eocd === -1) {
    throw new Error('Invalid ZIP archive (missing End of Central Directory).');
  }

  const entryCount = buf.readUInt16LE(eocd + 10);
  const cdOffset = buf.readUInt32LE(eocd + 16);
  let offset = cdOffset;
  let extractedFiles = 0;

  for (let idx = 0; idx < entryCount; idx += 1) {
    if (offset + 46 > buf.length || buf.readUInt32LE(offset) !== 0x02014b50) {
      throw new Error('Corrupt ZIP central directory.');
    }
    const method = buf.readUInt16LE(offset + 10);
    const compSize = buf.readUInt32LE(offset + 20);
    const uncompSize = buf.readUInt32LE(offset + 24);
    const nameLen = buf.readUInt16LE(offset + 28);
    const extraLen = buf.readUInt16LE(offset + 30);
    const commentLen = buf.readUInt16LE(offset + 32);
    const localOffset = buf.readUInt32LE(offset + 42);
    const rawName = buf.subarray(offset + 46, offset + 46 + nameLen).toString('utf8');
    offset += 46 + nameLen + extraLen + commentLen;

    const cleanName = rawName.replace(/\\/g, '/').replace(/^\/+/, '');
    if (!cleanName || cleanName.endsWith('/')) continue;
    const parts = cleanName.split('/').filter(Boolean);
    if (parts.some((part) => part === '..' || part === '.')) {
      throw new Error(`Unsafe ZIP entry path: ${rawName}`);
    }

    if (localOffset + 30 > buf.length || buf.readUInt32LE(localOffset) !== 0x04034b50) {
      throw new Error(`Corrupt ZIP local header for ${cleanName}`);
    }
    const lhNameLen = buf.readUInt16LE(localOffset + 26);
    const lhExtraLen = buf.readUInt16LE(localOffset + 28);
    const dataStart = localOffset + 30 + lhNameLen + lhExtraLen;
    const compData = buf.subarray(dataStart, dataStart + compSize);

    let out;
    if (method === 0) {
      out = compData;
    } else if (method === 8) {
      out = zlib.inflateRawSync(compData);
    } else {
      throw new Error(`Unsupported ZIP compression method ${method} for ${cleanName}`);
    }
    if (out.length !== uncompSize) {
      throw new Error(`Size mismatch extracting ${cleanName}`);
    }

    const dst = path.join(destDir, ...parts);
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.writeFileSync(dst, out);
    extractedFiles += 1;
  }

  if (extractedFiles === 0) {
    throw new Error('ZIP archive contained no files.');
  }
  return extractedFiles;
}

async function fetchReleaseZipFromGitHub(ref, opts, stageDir) {
  const isDefaultMain = ref === DEFAULT_REF;
  const isVersionTag = /^v\d+\.\d+\.\d+/.test(ref);
  if (!isDefaultMain && !isVersionTag) {
    return null;
  }

  const assetName = opts.skillOnly
    ? 'antigravity-theme-craft-skill-only.zip'
    : opts.lite
      ? 'antigravity-theme-craft-lite.zip'
      : 'antigravity-theme-craft-full.zip';
  const packLabel = opts.skillOnly
    ? 'standalone theme-craft skill (~20 KB)'
    : opts.lite
      ? 'Lite Starter Pack (7 themes, ~650 KB)'
      : 'Full Pack (15 themes, ~40 MB)';

  const releaseUrl = isDefaultMain
    ? `https://github.com/${DEFAULT_REPO}/releases/latest/download/${assetName}`
    : `https://github.com/${DEFAULT_REPO}/releases/download/${encodeURIComponent(ref)}/${assetName}`;

  console.log(`[1/3] Downloading ${packLabel} release package from GitHub...`);
  const timeoutMs = opts.lite || opts.skillOnly ? 45000 : 120000;
  const zipBuf = await downloadBuffer(releaseUrl, timeoutMs);
  extractZipBuffer(zipBuf, stageDir);
  return stageDir;
}

async function downloadRawFiles(ref, relPaths, stageDir, concurrency = 6) {
  const baseUrl = `https://raw.githubusercontent.com/${DEFAULT_REPO}/${encodeURIComponent(ref)}`;
  const queue = relPaths.slice();
  let completed = 0;

  async function worker() {
    while (queue.length > 0) {
      const rel = queue.shift();
      const url = `${baseUrl}/${rel}`;
      const buf = await downloadBuffer(url, 60000);
      const dst = path.join(stageDir, ...rel.split('/'));
      fs.mkdirSync(path.dirname(dst), { recursive: true });
      fs.writeFileSync(dst, buf);
      completed += 1;
    }
  }

  const workers = Array.from({ length: Math.min(concurrency, Math.max(1, relPaths.length)) }, () => worker());
  await Promise.all(workers);
  return completed;
}

async function fetchDirectFromGitHub(ref, selectedThemes, skillOnly, stageDir) {
  if (skillOnly) {
    console.log(`[1/3] Downloading standalone theme-craft skill (~45 KB, ref=${ref})...`);
    await downloadRawFiles(ref, SKILL_FILES, stageDir, 3);
    return stageDir;
  }

  const packLabel = selectedThemes.length === LITE_THEMES.length ? 'Lite Starter Pack (7 themes, ~650 KB)' : 'Full Pack (15 themes, skipping docs/sources)';
  console.log(`[1/3] Downloading ${packLabel} directly from GitHub (${ref})...`);

  // Step 1a: fetch core files + selected theme manifests first to discover exact wallpaper asset paths
  const initialFiles = [...CORE_FILES, ...selectedThemes.map((t) => `themes/${t}`)];
  await downloadRawFiles(ref, initialFiles, stageDir, 6);

  // Step 1b: collect referenced wallpaper assets and fetch them concurrently
  const assetSet = new Set();
  for (const tf of selectedThemes) {
    const parsed = JSON.parse(fs.readFileSync(path.join(stageDir, 'themes', tf), 'utf8'));
    for (const cfg of Object.values(parsed.wallpapers || {})) {
      if (cfg && cfg.src && cfg.src !== 'assets/logo.svg') {
        assetSet.add(cfg.src);
      }
    }
  }
  await downloadRawFiles(ref, Array.from(assetSet), stageDir, 6);
  return stageDir;
}

async function fetchGitHubArchiveFallback(ref, stageDir) {
  const archiveUrl = `https://codeload.github.com/${DEFAULT_REPO}/tar.gz/${encodeURIComponent(ref)}`;
  const tgzPath = path.join(stageDir, 'bundle.tar.gz');
  const extractDir = path.join(stageDir, 'extracted');
  fs.mkdirSync(extractDir, { recursive: true });

  console.log(`[1/3] Falling back to GitHub archive bundle (${ref})...`);
  const buf = await downloadBuffer(archiveUrl, 120000);
  fs.writeFileSync(tgzPath, buf);

  try {
    execFileSync('tar', ['-xzf', tgzPath, '-C', extractDir], { stdio: ['ignore', 'pipe', 'pipe'] });
  } catch (tarErr) {
    throw new Error(`tar extraction failed (${tarErr.message}). Please clone via git instead.`);
  }

  const entries = fs.readdirSync(extractDir).filter((name) =>
    fs.statSync(path.join(extractDir, name)).isDirectory(),
  );
  if (entries.length === 0) {
    throw new Error('Archive extracted no root directory.');
  }
  return path.join(extractDir, entries[0]);
}

function validateBundle(srcRoot, selectedThemes, skillOnly) {
  for (const rel of SKILL_FILES) {
    if (!fs.existsSync(path.join(srcRoot, ...rel.split('/')))) {
      throw new Error(`Missing required skill file: ${rel}`);
    }
  }
  if (skillOnly) return { themeCount: 0, assetPaths: [] };

  const manifestPath = path.join(srcRoot, 'plugin.json');
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  if (manifest.name !== PLUGIN_ID) {
    throw new Error(`Unexpected plugin.json name "${manifest.name}", expected "${PLUGIN_ID}"`);
  }

  const assetSet = new Set(['assets/logo.svg']);
  let themeCount = 0;
  for (const tf of selectedThemes) {
    const tp = path.join(srcRoot, 'themes', tf);
    if (!fs.existsSync(tp)) throw new Error(`Missing theme JSON: themes/${tf}`);
    const raw = fs.readFileSync(tp);
    if (raw.length > 64 * 1024) throw new Error(`Theme JSON exceeds 64 KiB: ${tf}`);
    const parsed = JSON.parse(raw.toString('utf8'));
    for (const [slot, cfg] of Object.entries(parsed.wallpapers || {})) {
      const rel = cfg && cfg.src;
      if (!rel) throw new Error(`Missing wallpaper src for ${tf}:${slot}`);
      const ap = path.join(srcRoot, ...rel.split('/'));
      if (!fs.existsSync(ap)) throw new Error(`Missing wallpaper asset: ${rel}`);
      const sz = fs.statSync(ap).size;
      if (rel.endsWith('.svg') && sz > 512 * 1024) throw new Error(`SVG > 512 KiB: ${rel}`);
      if (rel.endsWith('.webp') && sz > 4 * 1024 * 1024) throw new Error(`WebP > 4 MiB: ${rel}`);
      assetSet.add(rel);
    }
    themeCount += 1;
  }

  return { themeCount, assetPaths: Array.from(assetSet).sort() };
}

function copyFile(src, dst) {
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  fs.copyFileSync(src, dst);
  return fs.statSync(dst).size;
}

function findPreservedCustomThemes(targetRoot) {
  const themesDir = path.join(targetRoot, 'themes');
  if (!fs.existsSync(themesDir)) return [];
  return fs
    .readdirSync(themesDir)
    .filter((f) => f.endsWith('.json') && !BUILTIN_THEME_SET.has(f))
    .sort();
}

function deployPluginSafe(srcRoot, targetRoot, selectedThemes, assetPaths) {
  // CRITICAL UPGRADE SAFETY:
  // Never wipe themes/ or assets/! Only write/update the built-in files from this package
  // so any user-crafted themes & wallpapers placed in this folder are 100% preserved.
  fs.mkdirSync(targetRoot, { recursive: true });
  const preservedBefore = findPreservedCustomThemes(targetRoot);

  let totalBytes = 0;
  for (const rel of CORE_FILES) {
    totalBytes += copyFile(path.join(srcRoot, ...rel.split('/')), path.join(targetRoot, ...rel.split('/')));
  }
  for (const tf of selectedThemes) {
    totalBytes += copyFile(path.join(srcRoot, 'themes', tf), path.join(targetRoot, 'themes', tf));
  }
  for (const rel of assetPaths) {
    if (rel === 'assets/logo.svg') continue;
    totalBytes += copyFile(path.join(srcRoot, ...rel.split('/')), path.join(targetRoot, ...rel.split('/')));
  }

  return { totalBytes, preservedThemes: preservedBefore };
}

function deploySkillOnlySafe(srcRoot, targetRoot) {
  fs.mkdirSync(targetRoot, { recursive: true });
  let totalBytes = 0;
  totalBytes += copyFile(
    path.join(srcRoot, 'skills', 'theme-craft', 'SKILL.md'),
    path.join(targetRoot, 'SKILL.md'),
  );
  totalBytes += copyFile(
    path.join(srcRoot, 'skills', 'theme-craft', 'scripts', 'compose_theme.py'),
    path.join(targetRoot, 'scripts', 'compose_theme.py'),
  );
  totalBytes += copyFile(
    path.join(srcRoot, 'skills', 'theme-craft', 'scripts', 'generate_procedural.py'),
    path.join(targetRoot, 'scripts', 'generate_procedural.py'),
  );
  return totalBytes;
}

function checkSiblingCollisions(targetRoot, cleanLegacy) {
  const pluginsRoot = path.dirname(targetRoot);
  if (!fs.existsSync(pluginsRoot)) return;
  for (const entry of fs.readdirSync(pluginsRoot)) {
    const full = path.join(pluginsRoot, entry);
    if (path.resolve(full) === path.resolve(targetRoot)) continue;
    const mp = path.join(full, 'plugin.json');
    if (!fs.existsSync(mp)) continue;
    try {
      const m = JSON.parse(fs.readFileSync(mp, 'utf8'));
      if (m && m.name === PLUGIN_ID) {
        if (cleanLegacy && entry === 'theme-lab') {
          const customInLegacy = findPreservedCustomThemes(full);
          if (customInLegacy.length > 0) {
            console.log(
              `[PROTECTED] Skipped removing legacy folder ${full} because it contains custom theme(s): ${customInLegacy.join(', ')}`,
            );
          } else {
            fs.rmSync(full, { recursive: true, force: true });
            console.log(`[CLEANUP] Removed legacy dev folder: ${full}`);
          }
        } else {
          console.log(
            `[NOTICE] Sibling plugin with same name "${PLUGIN_ID}" exists at ${full}. ` +
              'Remove it (or re-run with --clean-legacy) so Antigravity does not drop duplicate plugin names.',
          );
        }
      }
    } catch {
      // Ignore unrelated malformed plugin manifests
    }
  }
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help) {
    printUsage();
    return;
  }

  const selectedThemes = opts.lite ? LITE_THEMES : ALL_THEMES;
  const localRoot = !opts.fromGitHub ? findLocalRepoRoot(selectedThemes, opts.skillOnly) : null;
  const stageDir = localRoot ? null : fs.mkdtempSync(path.join(os.tmpdir(), 'atc-install-'));

  try {
    let srcRoot = localRoot;
    if (srcRoot) {
      const modeLabel = opts.skillOnly
        ? 'standalone skill'
        : opts.lite
          ? 'Lite 7-theme bundle'
          : 'full 15-theme bundle';
      console.log(`[1/3] Reading prebuilt ${modeLabel} from local repository...`);
    } else {
      try {
        srcRoot = await fetchReleaseZipFromGitHub(opts.ref, opts, stageDir);
      } catch (releaseErr) {
        console.log(`[NOTICE] Release package unavailable (${releaseErr.message}); switching to direct file download...`);
      }
      if (!srcRoot) {
        try {
          srcRoot = await fetchDirectFromGitHub(opts.ref, selectedThemes, opts.skillOnly, stageDir);
        } catch (directErr) {
          console.log(`[NOTICE] Direct raw download failed (${directErr.message}); switching to archive fallback...`);
          srcRoot = await fetchGitHubArchiveFallback(opts.ref, stageDir);
        }
      }
    }

    const valLabel = opts.skillOnly
      ? 'theme-craft skill files'
      : `all ${selectedThemes.length} themes, wallpaper assets, and theme-craft skill`;
    console.log(`[2/3] Validating ${valLabel}...`);
    const { themeCount, assetPaths } = validateBundle(srcRoot, selectedThemes, opts.skillOnly);

    console.log(`[3/3] Installing safely to ${opts.target} (preserving any custom user themes)...`);
    let totalBytes = 0;
    let preservedThemes = [];
    if (opts.skillOnly) {
      totalBytes = deploySkillOnlySafe(srcRoot, opts.target);
    } else {
      const res = deployPluginSafe(srcRoot, opts.target, selectedThemes, assetPaths);
      totalBytes = res.totalBytes;
      preservedThemes = res.preservedThemes;
      checkSiblingCollisions(opts.target, opts.cleanLegacy);
    }

    const sizeLabel =
      totalBytes >= 1024 * 1024
        ? `${(totalBytes / (1024 * 1024)).toFixed(2)} MB`
        : `${(totalBytes / 1024).toFixed(1)} KB`;
    const dirName = path.basename(opts.target);

    console.log('');
    if (preservedThemes.length > 0) {
      console.log(`[PRESERVED] Kept ${preservedThemes.length} custom user theme(s) untouched: ${preservedThemes.join(', ')}`);
    }
    if (opts.skillOnly) {
      console.log(`Installed standalone theme-craft skill (${sizeLabel}) -> ${opts.target}`);
      console.log('Drop any photo, artwork, or GIF in Antigravity chat to craft a custom theme!');
    } else {
      const tier = opts.lite ? 'Lite Starter Pack' : 'Full Pack';
      console.log(`Installed ${DISPLAY_NAME} ${tier} (${themeCount} themes + skill, ${sizeLabel}) -> ${opts.target}`);
      console.log(`Open in Antigravity: customization://${dirName}`);
      console.log('Then click Apply on any preset under Themes, or drop any image/GIF in chat!');
    }
  } finally {
    if (stageDir) {
      fs.rmSync(stageDir, { recursive: true, force: true });
    }
  }
}

main().catch((err) => {
  console.error(`Install failed: ${err.message}`);
  process.exit(1);
});
