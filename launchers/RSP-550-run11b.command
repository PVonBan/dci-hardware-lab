#!/bin/bash
# DCI RSP-550 lab, run 11b (2026-12-16): the whole-bank lines of programs 101-126 again. Run 11 recorded them while its
# test batches still sat in slots 101-128 (NOTES 2026-12-16); run 11 restored the slots at its end (28 of 28).
# 101-126 are the factory "*" copies of 1-26: the same reverbs with Rev Lvl 100 and Dir Lvl 0 (wet-only).
# Nothing is written to the unit: no Bulk Load, no restore, program changes only. The runner's end prompts (follow-up
# round, restore) are answered by this script and write nothing ("restored: 0 of 0" is expected).
# Before it starts it waits for any running Mac CI job, then closes Recorder 8 if it is open; while it runs it holds
# the Mac (~/actions-runner/MAC-BUSY, priority 1: queued Mac jobs wait at their gate) and removes the hold at the end.
# Patching as run 11: interface outputs 3/4 -> RSP-550 inputs; RSP-550 outputs -> inputs 7/8; calibration loop 8 -> 2.
# Your part: double-click this, nothing else. About 35 minutes after the wait. Log: ~/Downloads/RSP-550/lab/run11b-log.txt
CAL_OUT="8"; CAL_IN="2"
set -uo pipefail
LAB="$HOME/Downloads/RSP-550/lab"
WORK="$HOME/Library/Caches/DCI-RSP550-lab"
NH="$HOME/Library/Caches/NocturneHall-build"
LOG="$LAB/run11b-log.txt"
BUSY="$HOME/actions-runner/MAC-BUSY"
OWN=0
if [ -f "$BUSY" ]; then
  NOTE="MAC-BUSY already there (not ours, left alone): $(head -c 200 "$BUSY")"
else
  echo "RSP-550 run 11b capture (live hardware, priority 1), started $(date '+%-I:%M %p'); ends by itself" > "$BUSY" && OWN=1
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
  PLAN="$LAB/run11/plan11b.txt"   # next to plan11.txt: the runner reads its stimuli from run11/stim
  { printf 'Z\t1\twav:labimp\tReference (drift): Large Hall 1\n'; sed -n '366,420p' "$LAB/run11/plan11.txt"; } > "$PLAN"
  echo "=== run 11b: $(grep -c . "$PLAN") lines (B 101-126 impulse + sweep, Z references)"
  E="$LAB/run5/empty.syx"
  printf 'done\n\n\n' | caffeinate -i "$BIN" run4 "$LAB" "$LAB/RSP550-backup-20261018-041833.syx" "$PLAN" "$E" "$E" "$E" "$E" 3 4 7 8 run11b "$CAL_OUT" "$CAL_IN"
  echo "exit $?"
} 2>&1 | tee "$LOG"
