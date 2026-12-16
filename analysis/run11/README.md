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
