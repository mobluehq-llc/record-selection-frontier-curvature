#!/bin/bash
# numbers and tables, figures, then main.pdf and supplement.pdf (two passes each so that cross-document references resolve)
set -e; cd "$(dirname "$0")"
/usr/local/bin/python3 -I make_numbers.py
/usr/local/bin/python3 make_later_tables.py
/usr/local/bin/python3 make_figs.py
# supplement first so supplement.aux exists when main.tex is read (xr); three rounds so both documents settle
for i in 1 2 3; do tectonic -X compile --keep-intermediates --outdir . supplement.tex 2>&1 | grep -iE "^error|undefined" || true; tectonic -X compile --keep-intermediates --outdir . main.tex 2>&1 | grep -iE "^error|warning: .*undefined|Overfull" || true; done
# gate: unresolved references print as ?? in the PDFs
for f in main supplement; do n=$(pdftotext $f.pdf - | grep -c '??' || true); [ "$n" = "0" ] || { echo "MISMATCH want 0 got $n unresolved refs in $f.pdf"; exit 1; }; done
