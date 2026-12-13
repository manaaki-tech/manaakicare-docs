#!/usr/bin/env python3
"""Paint the organisation name and code out of the December UAT screenshots.

SOURCES ARE NOT IN THIS REPO. The raw captures (made by
mc-e2e-tests/scripts/docs-shots/shots.ts) show the customer's organisation name
and the organisation segment of VC/EXR/SEP numbers, and this repository is
public. They live outside it:
    /home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09/uat-raw
Override with SCREENSHOT_SOURCES=/path.

The capture script writes paint-boxes.json next to the images: for each file,
the boxes [x, y, width, height] it found in the page, in viewport pixels, plus
the clip offset for cropped shots. This script paints each box (padded by 2px)
row by row with the most common colour beside it, and writes the results to
uat-painted/ beside the sources, compressed with tools/compress_pngs.mjs.
Nothing is hidden with CSS.

    python3 tools/redact_december_uat_screens.py
"""
import json
import os
import subprocess
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngkit

SOURCES = os.environ.get(
	'SCREENSHOT_SOURCES',
	'/home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09/uat-raw',
)
OUT = os.path.join(os.path.dirname(SOURCES), 'uat-painted')
PAD = 2


def paint(img, box):
	"""Paint each pixel row of the box with the most common colour just left
	and right of it on that row, so boxes that cross an edge (a dialog over a
	dimmed page) take the right colour above and below the edge."""
	x, y, w, h = box
	for yy in range(max(0, y), min(img.height, y + h)):
		side = [
			tuple(img.pixel(xx, yy)[:3])
			for xx in list(range(x - 4, x - 1)) + list(range(x + w + 1, x + w + 4))
			if 0 <= xx < img.width
		]
		pngkit.fill(img, (x, yy, w, 1), Counter(side).most_common(1)[0][0])


def main():
	boxes = json.load(open(os.path.join(SOURCES, 'paint-boxes.json')))
	os.makedirs(OUT, exist_ok=True)
	for name, entry in sorted(boxes.items()):
		src = os.path.join(SOURCES, name)
		if not os.path.exists(src):
			continue
		img = pngkit.read(src)
		ox, oy = entry['offset']
		painted = 0
		for bx, by, bw, bh in entry['boxes']:
			box = (bx - ox - PAD, by - oy - PAD, bw + 2 * PAD, bh + 2 * PAD)
			if box[0] >= img.width or box[1] >= img.height or box[0] + box[2] <= 0 or box[1] + box[3] <= 0:
				continue  # outside a cropped shot
			paint(img, box)
			painted += 1
		pngkit.write(os.path.join(OUT, name), img)
		print(f'{name}: {painted} box(es) painted')
	# Compress the painted copies the same way as everything in static/img.
	repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
	subprocess.run(['node', os.path.join(repo, 'tools', 'compress_pngs.mjs'), OUT], check=True)


if __name__ == '__main__':
	main()
