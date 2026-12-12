#!/usr/bin/env python3
"""Redact and place the three Virtual Clients screenshots added on 2026-12-09.

SOURCES ARE NOT IN THIS REPO. The captures show an organisation name and staff
names, and this repository is public. The untouched originals are kept outside
it:

    /home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09

Override with SCREENSHOT_SOURCES=/path if they are somewhere else.

    python3 tools/redact_virtual_clients_screens.py

Boxes are [x, y, width, height] in the SOURCE image's pixels, origin top-left,
and are also logged in tools/manual_redactions.json (keys vcs-1209-*). The
outputs are regenerated from scratch, so this is idempotent. Redaction paints
the surrounding background over the pixels (pngkit.redact); nothing is hidden
with CSS.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngkit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, 'static')
SOURCES = os.environ.get(
	'SCREENSHOT_SOURCES',
	'/home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09',
)

LISTING = 'ListingPage.png'                  # 1429 x 696
ADDRESS = 'AddressSearchResults.png'         # 1012 x 685
ACTIONS = 'RecordActions_button.png'         #  508 x 178, no names: copied as is

REGISTER = 'img/manual/virtual-clients/register-and-add-people/'
CLOSING = 'img/manual/virtual-clients/closing-and-fixing/'

# (box, sample): `sample` is where the fill colour is taken from.
REDACT = {
	LISTING: [
		# Organisation name under the "Virtual Clients" heading.
		([284, 120, 220, 20], (700, 130)),
		# Kaiawhina column body, one box per row so the row dividers (y = 420,
		# 458, 496, 534, 572, 633) survive. The column heading stays.
		([1236, 421, 166, 37], (1230, 440)),
		([1236, 459, 166, 37], (1230, 478)),
		([1236, 497, 166, 37], (1230, 516)),
		([1236, 535, 166, 37], (1230, 554)),
		([1236, 573, 166, 60], (1230, 600)),
	],
	ADDRESS: [
		# "· <organisation>" after the gender on each person card. The "·"
		# before it is painted too, so no dangling separator is left. Birth date
		# and gender stay.
		([192, 371, 138, 19], (600, 379)),
		([200, 522, 136, 19], (600, 531)),
		([200, 671, 136, 14], (600, 678)),
		# The organisation code, the middle segment of each VC number above the
		# card's first line. "VC-2026-" and the number after it stay.
		([167, 342, 37, 14], (300, 348)),
		([196, 493, 36, 14], (300, 500)),
		([196, 644, 36, 14], (300, 651)),
	],
}

# (source, destination, what it is)
OUTPUTS = [
	(LISTING, REGISTER + '09-virtual-clients-list-address-check.png',
	 'The Virtual Clients list with the address check box and the Kaiawhina column blank.'),
	(ADDRESS, REGISTER + '10-address-check-results.png',
	 'Address check results: "Yes, we know this address" and person cards.'),
	(ACTIONS, CLOSING + '09-record-actions-close-virtual-client.png',
	 'Record actions menu with "Close virtual client...".'),
]


def main():
	if not os.path.isdir(SOURCES):
		raise SystemExit(
			f'source captures not found at {SOURCES}\n'
			f'set SCREENSHOT_SOURCES=/path/to/captures'
		)

	for source, dest, what in OUTPUTS:
		path = os.path.join(SOURCES, source)
		if not os.path.exists(path):
			raise SystemExit(f'missing source: {path}')
		img = pngkit.read(path)
		for box, sample in REDACT.get(source, []):
			pngkit.redact(img, box, sample=sample)
			print(f'  redacted {box} in {source}')

		out_path = os.path.join(STATIC, dest)
		os.makedirs(os.path.dirname(out_path), exist_ok=True)
		pngkit.write(out_path, img)
		print(f'  {img.width:>5} x {img.height:<5} {dest}')
		print(f'  {"":>13} {what}')


if __name__ == '__main__':
	main()
