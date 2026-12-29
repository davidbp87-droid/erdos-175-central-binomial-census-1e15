#!/bin/sh
# Clean-copy reproduction: pilot at 10^9 (must match the previously
# VERIFIED census), full census at 10^15, independent verify2 recount,
# and verify.py adversarial checks. Outputs go to a temp dir.
set -eu
cd "$(dirname "$0")"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
gcc -O3 -o "$TMP/census175aq1" census175aq1.c -lm
nice -n 10 "$TMP/census175aq1" 1000000000 "$TMP/pilot.txt" "$TMP/pilot.ckpt" > "$TMP/pilot.log"
grep -q "f=6 count=139389 largest=973096960" "$TMP/pilot.log"
grep -q "minratio f=4 n=537927682" "$TMP/pilot.log"
echo "pilot 10^9 reproduces VERIFIED census"
nice -n 10 "$TMP/census175aq1" 1000000000000000 "$TMP/fle5_raw.txt" "$TMP/census.ckpt" > "$TMP/census.log"
grep -q "f=6 count=175302 largest=633868654739520" "$TMP/census.log"
grep -q "minratio f=6 n=633868654739520" "$TMP/census.log"
sort -n "$TMP/fle5_raw.txt" > "$TMP/fle5.txt"
cmp "$TMP/fle5.txt" f_le_5_1e15.txt
echo "census 10^15 reproduced; f<=5 list byte-identical"
g++ -O3 -o "$TMP/verify2" verify2.cpp
nice -n 10 "$TMP/verify2" "$TMP/fle5_v2.txt" > "$TMP/verify2.log"
grep -q "f=6 count=175302 largest=633868654739520" "$TMP/verify2.log"
grep -q "minratio f=6 n=633868654739520" "$TMP/verify2.log"
cmp "$TMP/fle5_v2.txt" f_le_5_1e15.txt
echo "verify2 independent recount agrees"
python3 verify.py f_le_5_1e15.txt
echo "RUN.SH PASS"
