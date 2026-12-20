# API reference

## Raw ECG

Import both functions from `py_crcrsa`. They accept the same arguments.

```python
crc_assessment(ecg, fs, *, resample_fs=4.0, resp_band=(0.08, 0.7),
               resp_freq=None, detection_lead=None)
rsa_assessment(ecg, fs, *, resample_fs=4.0, resp_band=(0.08, 0.7),
               resp_freq=None, detection_lead=None)
```

| Argument | Meaning |
| --- | --- |
| `ecg` | Finite three-channel or 12-lead array. See [input order](index.md#switch-to-a-recording). |
| `fs` | Original sampling rate in Hz. |
| `resample_fs` | Uniform output rate in Hz. Must exceed 1.2 Hz and twice the upper EDR cutoff. |
| `resp_band` | Increasing positive EDR cutoffs in Hz. |
| `resp_freq` | Optional reference in Hz, 0.04–0.60. Both pipelines still require usable EDR and peaks. |
| `detection_lead` | Zero-based lead index. Omit for automatic selection. |

## Reading the results

Both result classes expose two clocks. For beat-level analysis, pair
`beat_times_s` with `beat_rr_ms`. For the maps, pair `time` with the uniformly
sampled `rr_intervals` (ms) and `edr`. The original ECG samples at `r_peaks`
identify the detected beats. `valid_rr` has one entry per interval.

| Field | Interpretation |
| --- | --- |
| `time`, `frequencies` | Column times in seconds and row frequencies in Hz. Each map has shape `(len(frequencies), len(time))`. |
| `coi` | Maximum reliable period in seconds for each column. |
| `resp_freq`, `resp_rate_bpm` | Selected reference in Hz and breaths/min. |
| `resp_freq_source` | `"edr"` or `"supplied"`. |
| `quality` | Detection lead, polarity, lead count, RR plausibility and preprocessing diagnostics. |

### CRCResult

`crc_assessment` returns `crc`, `coherence` and `phase` (radians) as maps.
`median_crc` is a time series. `energy_crc` is the mean over time for each
frequency, including edges. `plot()` returns a Matplotlib figure.

### RSAResult

`rsa_assessment` returns `power` (ms²) as a map and `median_power` (ms²)
as a time series. See [the band definitions](methods.md#why-the-two-band-settings-matter).

### TimeDomainHRV

Call `result.time_domain_hrv()` on either result. It returns `mean_rr_ms`,
`sd_rr_ms` (sample standard deviation), `rmssd_ms`, `n_intervals` and
`n_pairs`. To retain only reviewed intervals, supply `interval_mask=mask`,
a Boolean array shaped like `valid_rr`. Exclusions break adjacent pairs.
At least two consecutive accepted intervals are required.

## Preprocessed signals

For aligned, finite, one-dimensional arrays, use these lower-level functions.
Pass the uniform sampling rate of the series as `fs` and increasing timestamps
in seconds spaced by `1 / fs`. Both functions return dictionaries.

| Call | Keys |
| --- | --- |
| `calculate_crc(rr_intervals, edr, time_edr, fs)` | `CRC`, `wct`, `phase`, `freqs`, `coi`, `xwt`, `xwt_method`, `xwt_error` |
| `calculate_rsa(rr_intervals, time_rr, fs)` | `CWT`, `power`, `freqs`, `coi` |

Use milliseconds for RR intervals and nonconstant RR and EDR series for CRC.
