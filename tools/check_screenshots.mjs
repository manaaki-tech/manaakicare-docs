#!/usr/bin/env node
// Check screenshots for private details before they are committed. The repo is public.
//
//   node tools/check_screenshots.mjs              # PNGs changed against origin/main, plus uncommitted ones
//   node tools/check_screenshots.mjs <file|dir>…  # these PNGs
//   npm run check:screenshots
//
// Reads each picture with OCR (two passes: normal at 2x, sparse text at 3x) and
// FAILS on any reference number that still shows an organisation segment, such
// as CL-2026-XXXX-00033. The demo organisation (…-DEMO-DEFAULT-…) and the "ORG"
// placeholder are fine. It WARNS on long digit runs that look like phone numbers.
// Optional: words in tools/.screenshot-denylist (one per line, not committed:
// customer and real people's names) also fail.
//
// OCR is not perfect: it can miss small text on grey chips. Look at every new
// picture by eye as well. Exit code 1 if anything failed.
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
import sharp from 'sharp';
import { createWorker } from 'tesseract.js';

const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname));
const CACHE = path.join(ROOT, 'node_modules', '.cache', 'tesseract');
// Letters after the year, then a hyphen and a digit, or cut off with an ellipsis.
const CODE = /\b[A-Z]{1,4}-20\d\d-([A-Z0-9]{3,})(?=-\d|…|\.\.\.|$)/g;
const ALLOWED = new Set(['ORG']);
const PHONE = /\b0\d{7,10}\b/;

function pngsUnder(target) {
  if (!fs.existsSync(target)) return [];
  if (fs.statSync(target).isFile()) return target.toLowerCase().endsWith('.png') ? [target] : [];
  return fs.readdirSync(target, { withFileTypes: true }).flatMap((e) => pngsUnder(path.join(target, e.name)));
}

function changedPngs() {
  const run = (cmd) => execSync(cmd, { cwd: ROOT, encoding: 'utf8' }).split('\n').filter(Boolean);
  const files = new Set([
    ...run('git diff --name-only --diff-filter=AM origin/main...HEAD'),
    ...run('git diff --name-only --diff-filter=AM HEAD'),
    ...run('git ls-files --others --exclude-standard'),
  ]);
  return [...files].filter((f) => f.toLowerCase().endsWith('.png')).map((f) => path.join(ROOT, f));
}

const denyFile = path.join(ROOT, 'tools', '.screenshot-denylist');
const deny = fs.existsSync(denyFile)
  ? fs.readFileSync(denyFile, 'utf8').split('\n').map((l) => l.trim().toLowerCase()).filter((l) => l && !l.startsWith('#'))
  : [];

const args = process.argv.slice(2);
const files = args.length ? args.flatMap(pngsUnder) : changedPngs();
if (!files.length) {
  console.log('No changed screenshots to check.');
  process.exit(0);
}

fs.mkdirSync(CACHE, { recursive: true });
const worker = await createWorker('eng', 1, { cachePath: CACHE });
let failed = 0;
for (const file of files) {
  const meta = await sharp(file).metadata();
  const words = new Set();
  for (const [scale, psm] of [[2, '3'], [3, '11']]) {
    await worker.setParameters({ tessedit_pageseg_mode: psm });
    const png = await sharp(file).removeAlpha().resize({ width: meta.width * scale }).png().toBuffer();
    const { data } = await worker.recognize(png);
    for (const w of data.text.split(/\s+/)) if (w) words.add(w);
  }
  const problems = [], warnings = [];
  for (const w of words) {
    for (const m of w.matchAll(CODE)) if (!ALLOWED.has(m[1])) problems.push(`organisation code in "${w.replace(m[1], '<letters>')}"`);
    if (PHONE.test(w)) warnings.push(`possible phone number "${w}"`);
    for (const d of deny) if (w.toLowerCase().includes(d)) problems.push(`denylisted word (line "${d.slice(0, 2)}…")`);
  }
  const rel = path.relative(ROOT, file);
  if (problems.length) {
    failed++;
    console.log(`FAIL  ${rel}\n      ${[...new Set(problems)].join('\n      ')}`);
  } else {
    console.log(`ok    ${rel}`);
  }
  for (const w of new Set(warnings)) console.log(`      warning: ${w}`);
}
await worker.terminate();
console.log(`${files.length} checked, ${failed} failed.${failed ? ' Paint these out (tools/pngkit.py) before committing.' : ''}`);
process.exit(failed ? 1 : 0);
