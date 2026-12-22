# py-crcrsa

Measure cardiorespiratory coupling (CRC) and respiratory heart rate variability
from a three-channel or 12-lead ECG. Both pipelines return time–frequency maps,
a respiratory-band trace and beat-level RR intervals.

| Question | Function | Output |
| --- | --- | --- |
| When do RR intervals and ECG-derived respiration vary together? | `crc_assessment` | Coherence-weighted cross-wavelet power |
| How much RR variability occurs near the breathing frequency? | `rsa_assessment` | RR wavelet power in ms² |

[Documentation](https://edupernaj.github.io/py_crcrsa/) · [API reference](https://edupernaj.github.io/py_crcrsa/api.html)

## Installation

For the published release, use `python -m pip install py-crcrsa` and import `py_crcrsa`.

## Try a two-minute recording

With Python 3.11 or newer, run the following in a fresh environment.
The example generates synthetic R waves, so no real ECG recordings are required.

```sh
git clone https://github.com/edupernaj/py_crcrsa.git
cd py_crcrsa
python -m pip install .
python examples/quickstart.py
```

The [example](https://github.com/edupernaj/py_crcrsa/blob/main/examples/quickstart.py)
modulates beat spacing and R-wave amplitude at **12 breaths/min**.
A reference run estimated **12.2 breaths/min** from the ECG and measured
**30.5 ms RMSSD**. It saves `crc.png` in the working directory.

![Synthetic CRC map with a sustained peak near 0.20 Hz and its time-mean frequency profile](https://raw.githubusercontent.com/edupernaj/py_crcrsa/main/docs/assets/synthetic-crc.png)

The horizontal band near 0.20 Hz follows the simulated breathing rhythm.
Shading marks regions susceptible to edge effects.

## Analyze your own ECG

Supply a finite NumPy array with one row per channel and one column per
sample, or its transpose. Use at least 30 seconds at more than 74 Hz.
Channel order is R, M, L or V1–V6, I, II, III, aVR, aVL, aVF.

```python
import numpy as np
from py_crcrsa import crc_assessment, rsa_assessment

# ecg is your raw recording, sampled here at 250 Hz.
crc = crc_assessment(ecg, fs=250)
rsa = rsa_assessment(ecg, fs=250, resp_freq=12 / 60)

print(crc.resp_rate_bpm, crc.resp_freq_source)
print(crc.time_domain_hrv().rmssd_ms)
print(np.nanmedian(rsa.median_power))
crc.plot().savefig("coupling.png", dpi=150)
```

Omit `resp_freq` to estimate one breathing frequency from ECG-derived
respiration (EDR). For paced breathing, supply the target in Hz.
`resp_freq` centers the summaries. Changing `resp_band` filters the EDR
differently and can change the entire CRC map.

## Methods and reproducibility

Both pipelines use a Morlet wavelet transform. CRC combines squared
cross-wavelet magnitude with wavelet coherence. The RSA pipeline computes
power from mean-centered RR intervals. Each band summary takes the median
across frequencies within ±0.05 Hz at each timestamp and masks unreliable
edges with `NaN`.

Across two research datasets, 118 recordings matched the reference
implementation in 2,558 numerical comparisons. Both implementations rejected
two more recordings for poor beat detection. These checks establish agreement
under matched settings. Physiological interpretation requires independent
validation. This python package is interded for use in research only.

- [Worked example and input guide](https://github.com/edupernaj/py_crcrsa/blob/main/docs/index.md)
- [Signal processing and references](https://github.com/edupernaj/py_crcrsa/blob/main/docs/methods.md)
- [API and output units](https://github.com/edupernaj/py_crcrsa/blob/main/docs/api.md)
- [Validation protocols and limitations](https://github.com/edupernaj/py_crcrsa/blob/main/docs/validation.md)
- [Development and documentation preview](https://github.com/edupernaj/py_crcrsa/blob/main/docs/development.md)

[MIT license](https://github.com/edupernaj/py_crcrsa/blob/main/LICENSE) ·
[Report an issue](https://github.com/edupernaj/py_crcrsa/issues)
