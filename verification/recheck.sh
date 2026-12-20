#!/bin/bash
set -eo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=${1:-/lab/02_PDN/antfix}
gds="$root/results/nangate45/ibex/antfix/6_final.gds"
cdl="$root/objects/nangate45/ibex/antfix/6_final_concat.cdl"
for f in "$gds" "$cdl" "$root/lvs/tapcheck.lylvs"; do
  test -s "$f" || { echo "Missing $f"; exit 1; }
  expected=$(awk -v n="$(basename "$f")" '$2==n {print $1}' "$here/inputs.sha256")
  echo "$expected  $f" | sha256sum -c - || { echo "Outside validated input set"; exit 1; }
done
out=$(mktemp -d "$root/lvs/recheck.XXXXXXXX")
echo "Results $out"
cd "$out"
cp "$gds" "$cdl" "$root/lvs/tapcheck.lylvs" .
klayout -b -rd input="$out/6_final.gds" -rd schematic="$out/6_final_concat.cdl" -rd target_netlist="$out/tapcheck.cir" -r "$out/tapcheck.lylvs" 2>&1 | tee tapcheck.log
test -s tapcheck.lvsdb
grep -F 'CONGRATULATIONS! Netlists match.' tapcheck.log
if grep -q 'must-connect' tapcheck.lvsdb; then echo 'Review well warnings'; exit 1; fi
