# From ECG to a coupling map

Heart rate variability is a central tool to measure autonomic response,
and its combination with respiratory information offers and increased
precision in its evaluation. Cardiorespiratory coupling analyzes and compares
the relationship between cardiac and respiratory activity.

A python module for cardiorespiratory coupling and heart rate variability assessment
using wavelet-based sequences with ECG information only.
Start with two minutes of synthetic data. Each breath changes both the amplitude of the
R waves and the spacing between successive beats.

## Run the example

Use Python 3.11 or newer in a fresh environment. From a terminal, run

```sh
git clone https://github.com/edupernaj/py_crcrsa.git
cd py_crcrsa
python -m pip install .
python examples/quickstart.py
```

The script writes `crc.png` in the current folder. Run it in a clean working
directory if you already have a figure with that name.

![Coupling concentrated near the simulated 0.20 Hz rhythm](assets/synthetic-crc.png)

Read the left panel across time. The bright band stays near 0.20 Hz,
equivalent to 12 breaths/min. The dashed curve marks the cone of influence.
Treat values in the shaded region with caution. The right panel averages each
frequency row over time, including the edges.

## Compare an estimate with a pacing target

From the repository root, reuse the generator interactively.

```python
import numpy as np
from examples.quickstart import synthetic_ecg
from py_crcrsa import crc_assessment, rsa_assessment

ecg = synthetic_ecg(fs=250, breathing_hz=0.2)
crc = crc_assessment(ecg, fs=250)
rsa = rsa_assessment(ecg, fs=250, resp_freq=0.2)
print(crc.resp_rate_bpm, rsa.resp_rate_bpm)
print(crc.crc.shape, crc.time.shape)
print(crc.quality)
print(crc.time_domain_hrv())
```

The reference run returned about 12.2 breaths/min for CRC. Welch peak
selection uses a discrete frequency grid. The RSA result reports exactly
12 breaths/min because you supplied that value. It cannot confirm adherence
to pacing.

To see what the summary selects, move the reference away from the simulated
rhythm. Continue in the same interpreter.

```python
other = rsa_assessment(ecg, fs=250, resp_freq=0.3)
np.testing.assert_allclose(rsa.power, other.power)
print(np.nanmedian(rsa.median_power), np.nanmedian(other.median_power))
```

The full power map stays the same. The median falls because the second
window excludes the strongest oscillation.

## Switch to a recording

Replace `synthetic_ecg(...)` with a finite two-dimensional array and set
`fs` to the original sampling rate. Use R/M/L or V1–V6, I, II, III, aVR,
aVL, aVF in that order. Either orientation is accepted. Supply at least
30 seconds and a sampling rate above 74 Hz. The comparison datasets used
250 Hz.

Review the detected peaks and `quality` before interpreting a map.
For variable pacing, use the [protocol example](validation.md).
For units and array shapes, see the [API reference](api.md).
