#!/usr/bin/env node
'use strict';

const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const PLUGIN_ID = 'antigravity-theme-craft';
const DISPLAY_NAME = 'Antigravity Theme Craft';
const DEFAULT_REPO = 'haruna-AIdev/antigravity-theme-craft';
const DEFAULT_REF = 'main';

const EXPECTED_THEMES = [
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

const CORE_FILES = [
  'plugin.json',
  'README.md',
  'assets/logo.svg',
  'skills/theme-craft/SKILL.md',
  'skills/theme-craft/scripts/compose_theme.py',
  'skills/theme-craft/scripts/generate_procedural.py',
];

function printUsage() {
  console.log(
    [
      'Antigravity Theme Craft - Zero-build cross-platform plugin installer',
      '',
      'Usage:',
      '  node scripts/install.cjs [options]',
      `  curl -fsSL https://raw.githubusercontent.com/${DEFAULT_REPO}/${DEFAULT_REF}/scripts/install.cjs | node - --from-github`,
      '',
      'Options:',
      '  --from-github       Download release bundle directly from GitHub',
      `  --ref <branch/tag>  Git branch or tag for --from-github (default: ${DEFAULT_REF})`,
      `  --target <dir>      Target plugin directory (default: ~/.gemini/config/plugins/${PLUGIN_ID})`,
      '  --skill-only        Install only skills/theme-craft/ into ~/.gemini/config/skills/theme-craft',
      '  --clean-legacy      Remove sibling ~/.gemini/config/plugins/theme-lab if present',
      '  -h, --help          Show this help message',
    ].join('\n'),
  );
}

function parseArgs(argv) {
  const opts = {
    fromGitHub: false,
    ref: DEFAULT_REF,
    target: path.join(os.homedir(), '.gemini', 'config', 'plugins', PLUGIN_ID),
    skillOnly: false,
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

  if (opts.skillOnly && !targetSpecified) {
    opts.target = path.join(os.homedir(), '.gemini', 'config', 'skills', 'theme-craft');
  }
  return opts;
}

function findLocalRepoRoot() {
  if (typeof __filename !== 'string' || __filename.startsWith('[') || !fs.existsSync(__filename)) {
    return null;
  }
  const candidate = path.resolve(path.dirname(__filename), '..');
  const ok =
    fs.existsSync(path.join(candidate, 'plugin.json')) &&
    fs.existsSync(path.join(candidate, 'skills', 'theme-craft', 'SKILL.md')) &&
    EXPECTED_THEMES.every((t) => fs.existsSync(path.join(candidate, 'themes', t)));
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

async function fetchGitHubArchive(ref, stageDir) {
  const archiveUrl = `https://codeload.github.com/${DEFAULT_REPO}/tar.gz/${encodeURIComponent(ref)}`;
  const tgzPath = path.join(stageDir, 'bundle.tar.gz');
  const extractDir = path.join(stageDir, 'extracted');
  fs.mkdirSync(extractDir, { recursive: true });

  console.log(`[1/3] Downloading ${DISPLAY_NAME} bundle (${ref}) from GitHub...`);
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

function validateBundle(srcRoot, skillOnly) {
  const skillMd = path.join(srcRoot, 'skills', 'theme-craft', 'SKILL.md');
  const composePy = path.join(srcRoot, 'skills', 'theme-craft', 'scripts', 'compose_theme.py');
  if (!fs.existsSync(skillMd) || !fs.existsSync(composePy)) {
    throw new Error('Missing skills/theme-craft/ files.');
  }
  if (skillOnly) return { themeCount: 0, assetPaths: [] };

  const manifestPath = path.join(srcRoot, 'plugin.json');
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  if (manifest.name !== PLUGIN_ID) {
    throw new Error(`Unexpected plugin.json name "${manifest.name}", expected "${PLUGIN_ID}"`);
  }

  const assetSet = new Set(['assets/logo.svg']);
  let themeCount = 0;
  for (const tf of EXPECTED_THEMES) {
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

function deployPlugin(srcRoot, targetRoot, assetPaths) {
  for (const sub of ['themes', 'assets', 'skills']) {
    const p = path.join(targetRoot, sub);
    if (fs.existsSync(p)) fs.rmSync(p, { recursive: true, force: true });
  }
  fs.mkdirSync(targetRoot, { recursive: true });

  let totalBytes = 0;
  for (const rel of CORE_FILES) {
    totalBytes += copyFile(path.join(srcRoot, ...rel.split('/')), path.join(targetRoot, ...rel.split('/')));
  }
  for (const tf of EXPECTED_THEMES) {
    totalBytes += copyFile(path.join(srcRoot, 'themes', tf), path.join(targetRoot, 'themes', tf));
  }
  for (const rel of assetPaths) {
    if (rel === 'assets/logo.svg') continue;
    totalBytes += copyFile(path.join(srcRoot, ...rel.split('/')), path.join(targetRoot, ...rel.split('/')));
  }
  return totalBytes;
}

function deploySkillOnly(srcRoot, targetRoot) {
  if (fs.existsSync(targetRoot)) fs.rmSync(targetRoot, { recursive: true, force: true });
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
          fs.rmSync(full, { recursive: true, force: true });
          console.log(`[CLEANUP] Removed legacy dev folder: ${full}`);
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

  const localRoot = !opts.fromGitHub ? findLocalRepoRoot() : null;
  const stageDir = localRoot ? null : fs.mkdtempSync(path.join(os.tmpdir(), 'atc-install-'));

  try {
    const srcRoot = localRoot || (await fetchGitHubArchive(opts.ref, stageDir));
    if (localRoot) {
      console.log(`[1/3] Reading prebuilt 15-theme bundle from local repository...`);
    }

    console.log('[2/3] Validating all 15 themes, wallpaper assets, and theme-craft skill...');
    const { themeCount, assetPaths } = validateBundle(srcRoot, opts.skillOnly);

    console.log(`[3/3] Installing to ${opts.target} ...`);
    const totalBytes = opts.skillOnly
      ? deploySkillOnly(srcRoot, opts.target)
      : deployPlugin(srcRoot, opts.target, assetPaths);

    if (!opts.skillOnly) {
      checkSiblingCollisions(opts.target, opts.cleanLegacy);
    }

    const sizeLabel =
      totalBytes >= 1024 * 1024
        ? `${(totalBytes / (1024 * 1024)).toFixed(1)} MB`
        : `${(totalBytes / 1024).toFixed(1)} KB`;
    const dirName = path.basename(opts.target);

    console.log('');
    if (opts.skillOnly) {
      console.log(`Installed standalone theme-craft skill (${sizeLabel}) -> ${opts.target}`);
    } else {
      console.log(`Installed ${DISPLAY_NAME} (${themeCount} themes + skill, ${sizeLabel}) -> ${opts.target}`);
      console.log(`Open in Antigravity: customization://${dirName}`);
      console.log('Then click Apply on any of the 15 presets under Themes, or drop any image/GIF in chat!');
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
