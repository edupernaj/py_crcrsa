# py-crcrsa

Wavelet analysis of cardiorespiratory coupling (CRC) and respiratory heart rate
variability from a raw ECG. Install the local project with Python 3.11 or newer and
`python -m pip install .`, or run `poetry install` for development.

## Run the example

After installing dependencies, run [quickstart.py](examples/quickstart.py)
from the repository root after running `poetry install`.

```sh
poetry run python examples/quickstart.py
```

The example generates two minutes of synthetic ECG at 12 breaths/min.
Compare the breathing rate estimated from EDR with the supplied RSA target
of 0.20 Hz. It also prints CRC, RR wavelet power, mean RR and RMSSD.
To use your own ECG, replace the synthetic array and set the sampling rate.
For spontaneous breathing, omit `resp_freq` from the RSA call.

## One recording

Supply a finite ECG array with channels in rows and samples in columns. The
transpose is also accepted. Use three R/M/L channels or 12 leads in the order
V1–V6, I, II, III, aVR, aVL, aVF. The initial reference recordings used 250 Hz.
Provide at least 30 seconds. The 37 Hz low-pass filter requires an acquisition
rate above 74 Hz. A 50 Hz notch is applied when the sampling rate exceeds 100 Hz.

```python
from py_crcrsa import crc_assessment, rsa_assessment

result = crc_assessment(ecg, fs=250)
print(result.resp_freq, result.resp_freq_source, result.resp_rate_bpm)
figure = result.plot()
hrv = result.time_domain_hrv()

# Use a prescribed target of 12 breaths/min for the RR power summary.
rsa = rsa_assessment(ecg, fs=250, resp_freq=0.2)
```

By default the strongest Welch spectral peak in the filtered ECG-derived
respiration (EDR) signal sets one reference frequency for the recording.
Both pipelines default to the CPT preprocessing band, `resp_band=(0.08, 0.7)` Hz,
for EDR filtering and peak selection. The wavelet grid ends at 0.6 Hz, so an
automatic peak above 0.6 Hz raises a ValueError. Supplying
`resp_freq` in Hz bypasses peak selection. Both calls require usable EDR and
beat detections. For a changing paced protocol, apply the known schedule to
the full maps in the research workflow.

The frequency reference determines the band for `result.median_crc` and
`rsa.median_power`. Summaries span ±0.05 Hz around the reference, with a
0.04 Hz lower limit and a cone-of-influence mask. The full maps
(`result.crc`, `rsa.power`) have one row per frequency and one column per
timestamp. `result.plot()` shows the CRC map and the mean CRC per frequency.

## Time-domain measurements

`result.rr_intervals` is the uniformly resampled RR series in ms (default
4 Hz). `result.beat_rr_ms` and `result.beat_times_s` retain the original
intervals and their end times. `time_domain_hrv()` uses the original intervals
and returns mean RR, sample standard deviation of RR, RMSSD in milliseconds,
and counts of accepted intervals and adjacent pairs. The 250–2500 ms screen
checks plausibility only. To restrict analysis to reviewed normal intervals,
pass a boolean `interval_mask` with one entry per beat interval. Excluded
intervals break consecutive pairs.

For already resampled data, import `calculate_crc` or `calculate_rsa` directly
from `py_crcrsa`. Run the synthetic tests with `poetry run pytest`.

## Compatibility checks

The [compatibility workflow](.github/workflows/compatibility.yml) tests the
installed wheel on Python 3.11–3.15 with the newest compatible dependencies
selected by pip. A separate Python 3.11 job pins all four direct dependencies
to their declared minimums. Update that job when changing the minimums.

To reproduce the minimum check from the repository root on macOS or Linux,
use a fresh environment outside the Poetry project environment.

```sh
python3.11 -m venv .venv-min
source .venv-min/bin/activate
python -m pip install . pytest numpy==2.2.6 scipy==1.15.3 matplotlib==3.10.3 pycwt==0.5.0b0
python -m pip check
python -m pytest -q tests
MPLBACKEND=Agg python examples/quickstart.py
deactivate
```
