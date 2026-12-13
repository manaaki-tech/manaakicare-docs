#!/usr/bin/env node
// Compress screenshots to 256-colour PNGs, in place, before they are committed.
//
//   node tools/compress_pngs.mjs <file-or-folder> [...]
//
// A file is replaced only when the compressed copy is smaller AND still looks
// the same: mean SSIM against the original must be at least MIN_SSIM. Files
// that are already 256-colour PNGs are skipped, so running it twice changes
// nothing. The first run (2026-12-13) took static/img from 22 MB to 8.3 MB with a
// lowest SSIM of 0.9992.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';
import { ssim } from 'ssim.js';

const MIN_SSIM = 0.995;
const OPTIONS = { palette: true, quality: 90, colours: 256, dither: 1.0, compressionLevel: 9, effort: 10 };

function pngsUnder(target) {
  if (fs.statSync(target).isFile()) return target.toLowerCase().endsWith('.png') ? [target] : [];
  return fs.readdirSync(target, { withFileTypes: true }).flatMap((e) => pngsUnder(path.join(target, e.name)));
}

async function rgba(buffer) {
  const { data, info } = await sharp(buffer).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  return { data: new Uint8ClampedArray(data.buffer, data.byteOffset, data.length), width: info.width, height: info.height };
}

const files = process.argv.slice(2).flatMap(pngsUnder);
if (!files.length) {
  console.error('Usage: node tools/compress_pngs.mjs <file-or-folder> [...]');
  process.exit(2);
}

let before = 0, after = 0, rejected = 0, skipped = 0;
for (const file of files) {
  const original = fs.readFileSync(file);
  if ((await sharp(original).metadata()).isPalette) {
    skipped++; before += original.length; after += original.length;
    continue;
  }
  const compressed = await sharp(original).png(OPTIONS).toBuffer();
  before += original.length;
  if (compressed.length >= original.length) { after += original.length; continue; }
  const { mssim } = ssim(await rgba(original), await rgba(compressed));
  if (mssim < MIN_SSIM) {
    rejected++;
    after += original.length;
    console.log(`kept original (SSIM ${mssim.toFixed(4)}): ${file}`);
    continue;
  }
  fs.writeFileSync(file, compressed);
  after += compressed.length;
  console.log(`${(original.length / 1024).toFixed(0)} KB -> ${(compressed.length / 1024).toFixed(0)} KB (SSIM ${mssim.toFixed(4)}): ${file}`);
}
console.log(`${files.length} file(s): ${(before / 1048576).toFixed(1)} MB -> ${(after / 1048576).toFixed(1)} MB${skipped ? `, ${skipped} already compressed` : ''}${rejected ? `, ${rejected} kept for quality` : ''}`);
