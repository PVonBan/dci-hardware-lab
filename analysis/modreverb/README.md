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
