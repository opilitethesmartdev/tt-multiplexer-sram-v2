#!/usr/bin/env python3
#
# Drop Magic's internal net-name labels from the top cell of the final GDS.
#
# With MAGIC_DEF_LABELS on, Magic's stream-out writes a text for every routed
# net (`_0137_`, `top_I.branch\[0\].check_mask.block\[1\]...vdpwr`, ...) on
# the metal *drawing* layers (datatype 0) of the top cell. In the shipped GDS
# they are ~1300 long strings that every viewer draws across the die.
#
# Checks still need them: Magic extraction and gds_short_check.py name the
# top-level nets (vdpwr, vgnd, ...) from these texts; without them the short
# check has no supply names to compare and passes trivially. So this is NOT
# part of the tt_top flow: run it as the very last step on the submission
# GDS/OAS, after density fill and the final gds_short_check.py.
#
# Only texts on datatype 0 of the top cell are removed. Pin labels live on the
# label datatype (x/10), which is all the GF180 LVS deck reads, and no shape is
# touched, so DRC, LVS and the geometry are unchanged.
#
# Usage:
#   klayout -b -r strip_net_labels.py -rd gds_in=<gds> -rd gds_out=<gds>
#   python3 strip_net_labels.py <gds_in> <gds_out>   (with the klayout module)
#
# SPDX-License-Identifier: Apache-2.0

import sys

try:
	import pya as db  # inside `klayout -b -r`
except ImportError:  # pragma: no cover - standalone with `pip install klayout`
	import klayout.db as db


def strip(gds_in, gds_out):
	ly = db.Layout()
	ly.read(gds_in)
	top = ly.top_cell()
	removed = 0
	for li in ly.layer_indexes():
		if ly.get_info(li).datatype != 0:
			continue
		shapes = top.shapes(li)
		texts = list(shapes.each(db.Shapes.STexts))
		for s in texts:
			shapes.erase(s)
		removed += len(texts)
	ly.write(gds_out)
	print(f'strip_net_labels: removed {removed} net labels from {top.name}')
	return removed


def main():
	try:
		src, dst = gds_in, gds_out  # noqa: F821 - set by `klayout -rd`
	except NameError:
		src, dst = sys.argv[1], sys.argv[2]
	strip(src, dst)


main()
