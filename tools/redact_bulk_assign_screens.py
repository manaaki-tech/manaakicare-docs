#!/usr/bin/env python3
"""Redact and place the five "assign kaimahi in bulk" screenshots (2026-12-09).

SOURCES ARE NOT IN THIS REPO. The captures show client names, staff names and
service names, and this repository is public. The untouched originals are kept
outside it:

    /home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09/bulk-assign

Override with SCREENSHOT_SOURCES=/path if they are somewhere else.

    python3 -I tools/redact_bulk_assign_screens.py

Boxes are [x, y, width, height] in the SOURCE image's pixels, origin top-left.
Redaction paints the surrounding background over the pixels (pngkit.redact);
nothing is hidden with CSS. The outputs are regenerated from scratch, so this
is idempotent, but it refuses to overwrite a file that is already there:
delete the output first if you mean to redo it.

Two kinds of edit:

  ERASE  paint a box with the colour sampled at `sample`.
  MOVE   cut a run of generic text ("Joins", "SEP-2026-...", "primary") out of
         a line, erase the line, and paste the run back at the left edge, so
         that painting a name out does not leave a wide empty gap before the
         words the reader still needs.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngkit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, 'static')
SOURCES = os.environ.get(
	'SCREENSHOT_SOURCES',
	'/home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09/bulk-assign',
)
DEST = 'img/manual/journey/'

LIST = 'BulkAssign_Select.png'                    # 2233 x 769
SAME = 'Assign1_SameForAll.png'                   #  964 x 718
EACH = 'Assign2_ChooseForEach.png'                #  966 x 726
PREVIEW = 'Assign1a_Flags_SkippedReadyNochange.png'  #  960 x 1213
DONE = 'PostAssignment1.png'                      #  967 x 465


def erase(box, sample):
	return ('erase', box, sample)


def erase_rows(box, sample_x):
	"""Like erase, but each pixel row takes the colour at (sample_x, that row).
	For the rows under the floating bar, whose background is a vertical shadow
	gradient that one flat colour would show up against."""
	return ('rows', box, sample_x)


def move(y, h, src, dest_x, erase_x, sample):
	"""Cut columns src=(x0, x1) from rows y..y+h, wipe columns erase_x=(x0, x1),
	paste the cut at dest_x."""
	return ('move', y, h, src, dest_x, erase_x, sample)


# ---- the care journeys list ------------------------------------------------
# Row names sit at y = 253, 332, 411, 490, 569, 648; the reference number is
# about 27 px below its name. Only its middle segment, the organisation code
# (x = 610 to 659), is painted; the rest of the number stays. Row backgrounds
# differ (ticked rows are darker), so each box samples its own row at x = 700
# (x = 760 for the reference number line).
LIST_OPS = []
for _y in (253, 332, 411, 490, 569):
	# Client name.
	LIST_OPS.append(erase([518, _y - 12, 140, 26], (700, _y)))
	# Service pill text, inside the pill outline. Row centres are 12 below the name.
	LIST_OPS.append(erase([858, _y + 1, 208, 22], (700, _y)))
	# Assigned Staff cell. Stops before the Start Date column at x = 1766.
	LIST_OPS.append(erase([1538, _y, 224, 24], (700, _y)))
	# Organisation code in the reference number.
	LIST_OPS.append(erase([610, _y + 20, 50, 14], (760, _y + 27)))
# The last two rows are cut off by the floating bar (y = 662 to 740), which hides
# most of the text but leaves slivers above and below it. The alert icon at
# x = 653 on row 6 stays. Boxes stop short of the bar.
LIST_OPS += [
	erase_rows([518, 636, 132, 26], 700),      # row 6 name
	erase_rows([858, 649, 190, 12], 840),      # row 6 service pill text
	erase_rows([1538, 648, 224, 13], 1500),    # row 6 assigned staff
	erase_rows([1748, 652, 7, 16], 1760),     # row 6 staff, last stroke past the bar
	erase_rows([858, 740, 190, 12], 840),      # row 7 service pill text
	erase_rows([1538, 741, 208, 14], 1500),    # row 7 assigned staff, with descenders
	erase_rows([610, 747, 50, 14], 760),       # row 7 organisation code
]

# ---- the dialogs -----------------------------------------------------------
# Sample x = 48 is inside the list panel and clear of text. The organisation
# code in each reference number is painted after the moves, so those boxes are
# where the code sits once the number has been moved left.
SAME_OPS = [
	# "<name> SEP-..." on two rows: name out, SEP moved left.
	move(489, 26, (153, 434), 62, (62, 440), (48, 500)),
	move(579, 26, (201, 482), 62, (62, 488), (48, 590)),
	# "service · staff" lines, and the line cut off by the footer.
	erase([60, 520, 480, 26], (48, 532)),
	erase([60, 610, 860, 11], (48, 616)),
	# Organisation code in the two reference numbers.
	erase([182, 491, 82, 21], (48, 500)),
	erase([182, 582, 82, 21], (48, 590)),
]

EACH_OPS = [
	move(306, 26, (153, 434), 62, (62, 440), (48, 320)),    # row 1 name
	erase([60, 338, 365, 26], (48, 350)),                   # service · staff
	erase([60, 368, 115, 26], (48, 380)),                   # staff, wrapped
	move(426, 26, (201, 317), 62, (62, 323), (48, 440)),    # row 2 name
	erase([60, 488, 360, 88], (48, 530)),                   # service · staff x3 lines
	erase([478, 488, 115, 26], (470, 500)),                 # dropdown value
	move(610, 15, (181, 296), 62, (62, 302), (48, 620)),    # row 3 name, cut off
	# Organisation code: row 1, and row 2 where it wraps to the second line.
	# Row 3's code is on a line hidden by the footer.
	erase([182, 309, 82, 21], (48, 320)),
	erase([61, 460, 84, 21], (48, 470)),
]

PREVIEW_OPS = [
	erase([55, 272, 800, 26], (868, 285)),                  # dropdown value
	# "Will assign <staff> to 5 care journeys": staff out, the rest moved up.
	move(432, 28, (424, 718), 174, (170, 718), (850, 445)),
	# Row 1..6: name out, SEP moved left.
	move(493, 26, (151, 432), 60, (58, 438), (48, 505)),
	move(584, 26, (179, 459), 60, (58, 465), (48, 596)),
	move(675, 26, (155, 436), 60, (58, 442), (48, 687)),
	move(766, 26, (188, 469), 60, (58, 475), (48, 778)),
	move(857, 26, (171, 452), 60, (58, 458), (48, 869)),
	move(948, 26, (155, 436), 60, (58, 442), (48, 960)),
	# Second lines. Keep only the generic words.
	move(523, 28, (277, 328), 60, (58, 590), (48, 537)),    # "Joins"
	move(614, 28, (391, 752), 60, (58, 756), (48, 628)),    # "Already assigned, nothing to change"
	move(705, 28, (277, 328), 60, (58, 442), (48, 719)),    # "Joins"
	move(796, 28, (277, 328), 60, (58, 532), (48, 810)),    # "Joins"
	move(887, 28, (277, 328), 60, (58, 442), (48, 901)),    # "Joins"
	move(978, 28, (337, 406), 60, (58, 600), (48, 992)),    # "isn't on"
]
# Organisation code in each row's reference number.
for _y in (495, 586, 677, 768, 859, 950):
	PREVIEW_OPS.append(erase([179, _y, 83, 21], (48, _y + 10)))

DONE_OPS = [
	erase([58, 270, 136, 26], (48, 282)),                   # client name
	move(300, 26, (185, 258), 61, (58, 261), (48, 312)),    # "primary"
]

# (source, ops, crop or None, destination, what it is)
# `crop` for the list: drop the sidebar and the blurred strip along the top.
# Dialogs are cropped to the dialog itself; see crop_dialog().
OUTPUTS = [
	(LIST, LIST_OPS, (400, 89, 1822, 680), '01-care-journeys-ticked-rows.png',
	 'Care Journeys list with ten rows ticked and the floating bar.'),
	(SAME, SAME_OPS, 'dialog', '02-assign-same-for-all.png',
	 'Assign kaimahi dialog, "Same kaimahi for all", nothing chosen yet.'),
	(EACH, EACH_OPS, 'dialog', '03-assign-choose-for-each.png',
	 'Assign kaimahi dialog, "Choose for each".'),
	(PREVIEW, PREVIEW_OPS, 'dialog', '04-assign-preview-skipped-no-change.png',
	 'Preview with Ready, No change and Skipped rows.'),
	(DONE, DONE_OPS, 'dialog', '05-assign-results.png',
	 'Results: "1 assigned", "Everything was saved."'),
]

MAX_WIDTH = 1400
CORNER = 16     # radius of the dialog's rounded corners, in px


def paste(img, seg, x, y):
	for r in range(seg.height):
		s = r * seg.stride
		d = (y + r) * img.stride + x * img.channels
		img.pixels[d:d + seg.stride] = seg.pixels[s:s + seg.stride]


def apply(img, ops):
	for op in ops:
		if op[0] == 'erase':
			pngkit.redact(img, op[1], sample=op[2])
		elif op[0] == 'rows':
			x, y, w, h = op[1]
			for yy in range(y, y + h):
				pngkit.redact(img, (x, yy, w, 1), sample=(op[2], yy))
		else:
			_, y, h, (s0, s1), dest, (e0, e1), sample = op
			seg = pngkit.crop(img, (s0, y, s1 - s0 + 1, h))
			pngkit.redact(img, (e0, y, e1 - e0 + 1, h), sample=sample)
			paste(img, seg, dest, y)


def crop_dialog(img):
	"""Crop to the dialog's own border and flatten the backdrop in its corners.

	The screenshots include a few pixels of the dimmed page behind the dialog,
	which carries slivers of the list underneath. Cut them off. A side where
	the dialog runs off the capture has no backdrop and is not cut.
	"""
	W, H = img.width, img.height

	def edge(points):
		# Index of the dialog's 1 px border (r = 229/230, next pixel 249).
		for k in range(10):
			if points(k)[0] in (228, 229, 230, 231) and points(k + 1)[0] == 249:
				return k
		return 0

	left = edge(lambda k: img.pixel(k, H // 2))
	right = W - 1 - edge(lambda k: img.pixel(W - 1 - k, H // 2))
	top = edge(lambda k: img.pixel(W // 2, k))
	bottom = H - 1 - edge(lambda k: img.pixel(W // 2, H - 1 - k))
	out = pngkit.crop(img, (left, top, right - left + 1, bottom - top + 1))

	backdrop = (124, 122, 119)
	# (is the left/right side cut, is the top/bottom side cut) per corner.
	cut_x = (left > 0, W - 1 - right > 0)
	cut_y = (top > 0, H - 1 - bottom > 0)
	for ix in (0, 1):
		for iy in (0, 1):
			if not (cut_x[ix] and cut_y[iy]):
				continue
			for dy in range(CORNER):
				for dx in range(CORNER):
					# Pixel centre's distance from the arc's centre.
					d = ((CORNER - dx - 0.5) ** 2 + (CORNER - dy - 0.5) ** 2) ** 0.5
					if d > CORNER:
						x = out.width - 1 - dx if ix else dx
						y = out.height - 1 - dy if iy else dy
						pngkit.fill(out, (x, y, 1, 1), backdrop)
	return out


def main():
	if not os.path.isdir(SOURCES):
		raise SystemExit(
			f'source captures not found at {SOURCES}\n'
			f'set SCREENSHOT_SOURCES=/path/to/captures'
		)

	for source, ops, crop, name, what in OUTPUTS:
		out_path = os.path.join(STATIC, DEST, name)
		if os.path.exists(out_path):
			raise SystemExit(f'refusing to overwrite {out_path}')
		path = os.path.join(SOURCES, source)
		if not os.path.exists(path):
			raise SystemExit(f'missing source: {path}')

		img = pngkit.read(path)
		apply(img, ops)
		img = crop_dialog(img) if crop == 'dialog' else pngkit.crop(img, crop)
		img = pngkit.scale_to_width(img, MAX_WIDTH)

		os.makedirs(os.path.dirname(out_path), exist_ok=True)
		pngkit.write(out_path, img)
		print(f'  {img.width:>5} x {img.height:<5} {DEST}{name}')
		print(f'  {"":>13} {what}')


if __name__ == '__main__':
	main()
