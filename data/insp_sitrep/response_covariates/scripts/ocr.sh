#!/bin/bash
cd "$(dirname "$0")/.."
L=fra; tesseract --list-langs 2>/dev/null | grep -q '^fra$' || L=eng
for n in 007 008 009 010 011 012 014; do
  tmp=ocr/tmp_$n; mkdir -p $tmp
  pdftoppm -r 200 -png ../raw/SitRep_MVE_$n-2026.pdf $tmp/p
  : > ocr/SitRep_MVE_$n-2026.ocr.txt
  for p in $(ls $tmp/p*.png | sort); do tesseract $p - -l $L --psm 6 >> ocr/SitRep_MVE_$n-2026.ocr.txt 2>/dev/null; echo "<<<PAGEBREAK>>>" >> ocr/SitRep_MVE_$n-2026.ocr.txt; done
  echo done $n >> ocr/progress.log
done
