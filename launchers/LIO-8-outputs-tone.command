#!/bin/bash
# DCI LIO-8 output check: a 1 kHz tone at -30 dBFS on outputs 1/2, 3/4, 5/6, 7/8 in turn, 10 s each (no MIDI).
# For each pair it prints which interface inputs see the tone, so a patching or routing fault shows at once.
# Outputs 1/2 often feed the monitors: keep them low. Added 2026-11-30.
# Log: ~/Downloads/RSP-550/lab/outputs-log.txt
set -uo pipefail
LAB="$HOME/Downloads/RSP-550/lab"
WORK="$HOME/Library/Caches/DCI-RSP550-lab"
NH="$HOME/Library/Caches/NocturneHall-build"
LOG="$LAB/outputs-log.txt"
mkdir -p "$WORK"
{
  echo "=== $(date)"
  CMAKE="$(command -v cmake || true)"; [[ -x "$CMAKE" ]] || CMAKE="$NH/cmake/CMake.app/Contents/bin/cmake"
  JUCE="$NH/JUCE"; [[ -d "$JUCE" ]] || JUCE="$HOME/Library/Caches/SSP550-build/JUCE"
  [[ -x "$CMAKE" && -d "$JUCE" ]] || { echo "Missing CMake or JUCE (expected in $NH)"; exit 1; }
  BIN="$WORK/build/rsplab_artefacts/Release/rsplab"
  if [[ ! -x "$BIN" || -n "$(find "$LAB/Source" -newer "$BIN" -type f | head -1)" ]]; then
    echo "=== building rsplab"
    "$CMAKE" -S "$LAB" -B "$WORK/build" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release -DJUCE_PATH="$JUCE" > "$WORK/configure.log" 2>&1 || { tail -20 "$WORK/configure.log"; exit 1; }
    "$CMAKE" --build "$WORK/build" --target rsplab -j "$(sysctl -n hw.ncpu)" > "$WORK/build.log" 2>&1 || { grep -E "error" "$WORK/build.log" | head -20; exit 1; }
  fi
  for p in "1 2" "3 4" "5 6" "7 8"; do
    set -- $p
    echo "=== outputs $1/$2"
    "$BIN" tone "$1" "$2" 1000 -30 &
    pid=$!; sleep 10; kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null; sleep 1
  done
  echo "=== done"
} 2>&1 | tee "$LOG"
