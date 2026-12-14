#!/usr/bin/env node
// Draw a bright red rounded outline on a screenshot, to point the reader at one area.
//
//   node tools/highlight_png.mjs <in.png> <out.png> x,y,w,h [x,y,w,h ...]
//   node tools/highlight_png.mjs <in.png> <out.png> poly:x1,y1:x2,y2:...
//
// Boxes are in the image's own pixels. Each is drawn 8px larger on every side, so
// the outline does not touch the thing it frames. Use poly: for an L-shaped
// outline (for example a button plus the wider menu that opens under it), so the
// frame does not cross a neighbouring button; give its exact corner points. The result is saved as a
// 256-colour PNG, like tools/compress_pngs.mjs. Paint out private details first
// (tools/pngkit.py), then highlight, so the outline is never painted over.
import sharp from 'sharp';

const [input, output, ...specs] = process.argv.slice(2);
if (!input || !output || !specs.length) {
  console.error('Usage: node tools/highlight_png.mjs <in.png> <out.png> x,y,w,h [x,y,w,h ...]');
  process.exit(2);
}
const PAD = 8, STROKE = 4, COLOUR = '#e0102a';
const { width, height } = await sharp(input).metadata();
const rects = specs.map((s) => {
  if (s.startsWith('poly:')) {
    const points = s.slice(5).split(':').map((p) => p.split(',').join(',')).join(' ');
    return `<polygon points="${points}" fill="none" stroke="${COLOUR}" stroke-width="${STROKE}" stroke-linejoin="round"/>`;
  }
  const [x, y, w, h] = s.split(',').map(Number);
  return `<rect x="${x - PAD}" y="${y - PAD}" width="${w + 2 * PAD}" height="${h + 2 * PAD}" rx="12" ry="12" fill="none" stroke="${COLOUR}" stroke-width="${STROKE}"/>`;
});
const svg = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}">${rects.join('')}</svg>`);
await sharp(input)
  .composite([{ input: svg, top: 0, left: 0 }])
  .png({ palette: true, quality: 90, colours: 256, dither: 1.0, compressionLevel: 9, effort: 10 })
  .toFile(output);
console.log(`highlighted ${specs.length} area(s): ${output}`);
