#!/usr/bin/env python3
"""Redact and place the four closure-review screenshots added on 2026-12-09.

SOURCES ARE NOT IN THIS REPO. The captures show a requester's name, the
requester's organisation, a Police case number, a client name and free-text
test notes, and this repository is public. The untouched originals are kept
outside it:

    /home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09/closure-review

Override with SCREENSHOT_SOURCES=/path if they are somewhere else.

    python3 tools/redact_closure_review_screens.py

Boxes are [x, y, width, height] in the SOURCE image's pixels, origin top-left.
Each box covers one text run, so headings, badges, buttons and generic words
survive. Redaction paints the surrounding background over the pixels
(pngkit.redact); nothing is hidden with CSS. Outputs are regenerated from
scratch, so this is idempotent.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngkit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, 'static')
SOURCES = os.environ.get(
	'SCREENSHOT_SOURCES',
	'/home/amj/dev/.manaakicare-docs-screenshot-originals/2026-12-09/closure-review',
)

REVIEW = 'reviewClosureApprovalModal.png'              # 1467 x 1014
REJECT = 'Rejection_modal.png'                         # 1471 x 1018
APPROVE = 'ApprovalInformatin.png'                     # 1470 x 1014
NOT_FOUND = 'SearchAddress_NotFound.png'               # 1215 x 613, no names: copied as is

CLOSURES = 'img/manual/virtual-clients/closures-and-consent/'
REGISTER = 'img/manual/virtual-clients/register-and-add-people/'

# (box, sample): `sample` is where the fill colour is taken from. Samples are
# explicit because the default (just left of the box) lands on a letter when the
# box starts mid-sentence.
REDACT = {
	REVIEW: [
		# "Requested by <name> on 3 Nov 2026, 10:24 pm — <organisation>" (wraps to a
		# second line). The dash before the organisation goes too, so none dangles.
		([186, 102, 198, 25], (820, 115)),
		([641, 102, 131, 26], (820, 115)),
		([43, 131, 98, 24], (300, 142)),
		# "Notes from <first name>", then the free-text junk note.
		([186, 358, 88, 24], (500, 370)),
		([68, 391, 250, 27], (500, 405)),
		# PO case number: card heading, and "Female, 45, Victim on <number>".
		([919, 107, 96, 25], (1300, 118)),
		([1139, 325, 96, 23], (1260, 336)),
		# "<first name> sees your reason on the request."
		([1114, 508, 89, 24], (1200, 550)),
		# The organisation code, the middle segment of the VC number under
		# "Female, 45". Stops above the link's underline at y = 593.
		([225, 572, 59, 18], (600, 580)),
	],
	REJECT: [
		([188, 104, 196, 26], (820, 118)),
		([644, 104, 131, 26], (820, 118)),
		([45, 134, 98, 24], (300, 145)),
		([188, 361, 88, 24], (500, 373)),
		([70, 394, 250, 27], (500, 408)),
		([921, 110, 96, 25], (1300, 121)),
		([1141, 328, 96, 23], (1260, 339)),
		([1116, 511, 89, 24], (1200, 553)),
		# Placeholder "Let <first name> know what to do next..." in the reason box.
		([955, 657, 90, 24], (1300, 690)),
		# "10 more characters needed — <first name> will see this."
		([1203, 788, 89, 22], (1430, 799)),
		([227, 575, 59, 18], (600, 583)),
	],
	APPROVE: [
		([189, 101, 196, 26], (820, 115)),
		([644, 101, 131, 26], (820, 115)),
		([46, 131, 97, 24], (300, 142)),
		([921, 107, 97, 25], (1300, 118)),
		([1142, 325, 96, 23], (1260, 336)),
		([1117, 508, 89, 24], (1200, 550)),
	],
}

# (source, destination, what it is)
OUTPUTS = [
	(REVIEW, CLOSURES + '11-review-closure-request.png',
	 'Review closure request: the request, the person, "Approve closure" and "Reject".'),
	(REJECT, CLOSURES + '12-reject-with-reason.png',
	 'Review closure request with the reject step: "Why are you rejecting this?".'),
	(APPROVE, CLOSURES + '13-approve-and-close.png',
	 'Review closure request with the approve step: "Approve and close".'),
	(NOT_FOUND, REGISTER + '11-address-check-no-match.png',
	 'Address check, "No, we don\'t know ..."; no names, re-encoded only.'),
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
