#!/bin/bash
# DCI RSP-550 lab, run 12 (2026-12-17; owner 4:54 AM ET: SSP-550 1.8.0 holds until run 12 is done). Targeted, about
# 45 minutes: batch A = Drum Ambience's Edge + EQ path (Edge only, Edge off, direct only, EQ flat, Edge Sens / Rel series,
# the effect-only Ambience on the level series and anti-phase noise); batch C = Light Phaser rate / depth / manual
# series. Plan: devices/rsp550/make_run12.py (dci-hardware-lab).
# Patching as run 11: interface outputs 3/4 -> RSP-550 inputs; RSP-550 outputs -> inputs 7/8; calibration loop 8 -> 2.
# Your part: double-click this, then answer the >>> prompts: two batch loads (Bulk Load on the unit) near the start,
# the restore of slots 101-128 at the end. Before it starts it waits for a running Mac CI job, closes Recorder 8, and
# holds the Mac (~/actions-runner/MAC-BUSY, priority 1) until it ends. Log: ~/Downloads/RSP-550/lab/run12-log.txt
CAL_OUT="8"; CAL_IN="2"
set -uo pipefail
LAB="$HOME/Downloads/RSP-550/lab"
WORK="$HOME/Library/Caches/DCI-RSP550-lab"
NH="$HOME/Library/Caches/NocturneHall-build"
LOG="$LAB/run12-log.txt"
BUSY="$HOME/actions-runner/MAC-BUSY"
OWN=0
if [ -f "$BUSY" ]; then
  NOTE="MAC-BUSY already there (not ours, left alone): $(head -c 200 "$BUSY")"
else
  echo "RSP-550 run 12 capture (live hardware, priority 1), started $(date '+%-I:%M %p'); ends by itself" > "$BUSY" && OWN=1
  NOTE="MAC-BUSY set: Mac jobs queued from now wait at their gate until this run ends"
fi
trap '[ "$OWN" = 1 ] && rm -f "$BUSY"' EXIT
{
  echo "=== $(date)"
  echo "$NOTE"
  t0=$(date +%s)
  while pgrep -f 'Runner.Worker' > /dev/null; do
    if [ $(( $(date +%s) - t0 )) -ge 5400 ]; then echo "a Mac job is still running after 90 min: stopping (start this again later)"; exit 6; fi
    echo "  $(date '+%-I:%M %p') waiting for the running Mac job to finish"
    sleep 60
  done
  if pgrep -x Recorder8TE > /dev/null; then echo "closing Recorder 8 (it shares the interface)"; pkill -x Recorder8TE; sleep 5; fi
  CMAKE="$(command -v cmake || true)"; [[ -x "$CMAKE" ]] || CMAKE="$NH/cmake/CMake.app/Contents/bin/cmake"
  JUCE="$NH/JUCE"; [[ -d "$JUCE" ]] || JUCE="$HOME/Library/Caches/SSP550-build/JUCE"
  BIN="$WORK/build/rsplab_artefacts/Release/rsplab"
  if [[ ! -x "$BIN" || -n "$(find "$LAB/Source" -newer "$BIN" -type f | head -1)" ]]; then
    [[ -x "$CMAKE" && -d "$JUCE" ]] || { echo "Missing CMake or JUCE (expected in $NH)"; exit 1; }
    echo "=== building rsplab"
    "$CMAKE" -S "$LAB" -B "$WORK/build" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release -DJUCE_PATH="$JUCE" > "$WORK/configure.log" 2>&1 || { tail -20 "$WORK/configure.log"; exit 1; }
    "$CMAKE" --build "$WORK/build" --target rsplab -j "$(sysctl -n hw.ncpu)" > "$WORK/build.log" 2>&1 || { grep -E "error" "$WORK/build.log" | head -20; exit 1; }
  fi
  echo "=== loop check (80 s)"
  "$BIN" loopcheck "$LAB" 3 4 7 8 || { echo "LOOP PROBLEM: fix the cable or jack it names and start this again"; exit 5; }
  echo "=== run 12: $(grep -c . "$LAB/run12/plan12.txt") lines"
  caffeinate -i "$BIN" run4 "$LAB" "$LAB/RSP550-backup-20261018-041833.syx" "$LAB/run12/plan12.txt" "$LAB/run4/restore-101-128.syx" "$LAB/run12/tests12A.syx" "$LAB/run5/empty.syx" "$LAB/run12/tests12C.syx" 3 4 7 8 run12 "$CAL_OUT" "$CAL_IN"
  echo "exit $?"
} 2>&1 | tee "$LOG"
