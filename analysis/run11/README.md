# Run 11 analysis (2026-12-16)

The RSP-550's run 11 (recorded 2026-12-15 4:48 PM - 2:12 AM ET) against SSP-550 1.7.5, for the five open items of the
plug-in's MODEL_DECISIONS M27: program EQ (ambience and every step of the delay path), emphasis clipping, rotary level,
phaser, vocoder. Results: dci-effects `effects/SSP550/analysis/MODEL_DECISIONS.md` M32-M38; lessons in `NOTES.md`.

    export RUN11_LAB=~/Downloads/RSP-550/lab          # or a staged copy with run11/, capture/run11/, capture/stimulus.wav, the backup .syx
    export SSP550TEST=<build>/SSP550Test              # dci-effects: cmake --build build -j2 --target SSP550Test
    python3 render.py                                 # ./ours: the same stimuli through the plug-in, bank in slot order + batches A / C
    python3 analyse.py [eq|clip|rotary|routing|phaser|vocoder]

`common.py` loads a capture with the loop latency (1133) and return gains (L -4.1, R -4.6 dB) removed; `tf.py` the
std stimulus's sweep response, `tf2.py` the -12 dBFS sweep's, `lev.py` tone level / residual / harmonic lines, `rbj.py`
RBJ shelf and peak responses for the EQ fits, `modmap.py` a time-band gain map for modulated programs.

## 1.8.0 fits (2026-12-17)
Scripts that set or checked SSP-550 1.8.0 (MODEL_DECISIONS "1.8.0" section). They render through an SSP550Test built
with `#define SSP_TUNE_SHAPE 1` at the top of Effects.cpp (environment variables T_* override the fitted constants):
`m33.py` (EQ steps), `ph.py` / `ph2.py` (phaser rate from the sweep's level envelope), `rot.py` / `rot2.py` (rotary music
bands, tone levels and spread), `voc.py` / `vocfit.py` (vocoder octaves, impulse gate, band fit), `amb.py`-`amb4.py`,
`ambfit*.py` (Ambience refit on A118; factory 35-37; level series; anti-phase).
