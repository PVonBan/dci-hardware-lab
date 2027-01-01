# Mod Reverb (algorithm 36) as one still impulse plus a motion stage (2027-01-01, for DCI Convolver)

No new session: run 10 `A-116` (Heaven, effect only) and run 11 `C-126` (the same with Mod Depth 0). Six impulses a take.
Scripts ran from one work folder (paths `/tmp/mr`, `lab/` staged from `~/Downloads/RSP-550/lab`): b (repeats, lags), d/g (model),
h (one clock for all impulses, held-out test), j (full band, pink and long tones), k (clean-up, tail past the noise), r (renders).

- Mod Depth 0: repeats match (correlation 1.00). Mod on: 0.3-0.5, the same from 0.1 to 1 s, so the motion is outside the reverb's loops.
- The stage sits after the reverb: still reverb + each side delayed 0 to 2.083 ms by a triangle at **2.0027 Hz for Mod Rate 4.0**
  (half the displayed rate), sides 180 degrees apart, both delayed sides cross-mixed (Cross Mix 100). The LFO runs freely: one phase
  predicts all four impulses.
- Held-out null (fit on three impulses, predict the fourth): -27 dB, 300 Hz-6 kHz; -20 dB, 60 Hz-18 kHz. Best mix of the other three
  snapshots: -1.1 dB. Another session's pink noise -15 / -16 dB, long tones -19 / -17 dB, relative to the reverb alone.
- Paths need short filters (+-24 samples): the Depth-0 take already holds the cross mix with a one-sample offset between sides.
- **SSP-550 (next 0.x):** ModReverbFx modulates inside the reverb's loops; the unit does not.
- Only Rate 4 / Depth 100 / triangle is measured. Hell (wave 1, rate 10, direct on) has no Depth-0 take: not fitted.
- The left return sagged in several run-10 takes (up to 10 dB within one take): use the right side's level, or the unsagged repeats.
- Effect-only takes usable as Convolver responses, 30-50 dB of clean decay, true stereo from impL / impR: Large Hall 1, Large Hall 2,
  Medium Hall 2, Large Room, Small Room, Warm Plate, Bright Plate, Heaven.
- `ts.py`: the eight true-stereo factory responses for DCI Convolver (impL / impR, left return repaired against an unsagged mono repeat).
  Look at every file's decay per path: two of eight first drafts had a wrong low-frequency tail that the numbers did not show
  (a rumble in the recording; a slope fitted on noise).

## The structure, solved (2027-01-01 1:40 PM ET, for DCI Convolver 0.6.0)
Side = still + its own copy + the OTHER side's copy through a first-order low cut. All three at one level (fitted: 1.007 and 0.992 of the
still part). Low cut 688 Hz. The copies lose a little top (0.106 of the middle sample on each neighbour: -0.9 dB at 8 kHz, -3.3 dB at 16 kHz,
what straight-line reads do on average). The recorder's right side is 0.488 samples early: with that undone no path filters are needed.
- Held out (fitted on strikes 1 2 4, read on 3): **-16.9 dB, 60 Hz-18 kHz**; -20.9 dB in 1-4 kHz. Free filters of 33 taps on every path: -18.5 / -19.2.
  The same script with the earlier general shape (0.5 / 0.43 / 0.21, no low cut) on the Depth-0 take: -1.4 dB.
- A Mod Depth 0 take already holds the copies (left = 2 S_L + c S_R). `drift.py` takes them out: the response for a Motion stage of your own.
- `motionfit.py` (the fit; runs on the Mac through dci-recorder8 `mac-run.sh`, numpy in a temporary venv), `compare.py` (a render of the plug-in
  against the recording), `model_vs_plugin.py` (the plug-in against the fitted model: -33.4 dB).
- **SSP-550's next 0.x**: this is the stage to put after the loops.
