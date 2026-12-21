# Numerical validation

The release comparison ran the package and the original [crc-analysis](https:\\github.com/edupernaj/crc-analysis)
pipelines on the same recordings with matched settings. Both used 250 Hz
ECG and 4 Hz resampling. The figures below count recordings, including
repeated sessions.

| Dataset | Available | Compared | Quality rejections | Array comparisons |
| --- | ---: | ---: | ---: | ---: |
| DRKS00034187 | 73 | 72 | 1 | 1,224 |
| RIS RSA 25 | 47 | 46 | 1 | 1,334 |
| Total | 120 | 118 | 2 | 2,558 |

Maximum observed absolute error was zero for all compared arrays.
Checks included peak indices, RR intervals, processed EDR, time and frequency
grids, cone of influence, CRC, coherence, phase and RR power. Peak indices and
frequency rows required exact equality. Other arrays used absolute tolerance
1e-10 and relative tolerance 1e-8, with a circular absolute difference for
phase and matching NaN positions for the median traces.

## Fixed reference

DRKS00034187 included baseline, cold pressor and recovery conditions plus
four additional recordings. The EDR filter used 0.08–0.70 Hz. A common
0.20 Hz reference aligned the summaries, including during spontaneous
breathing. This comparison did not assess the accuracy of automatic
respiratory estimates.

## Incremental pacing

RIS RSA 25 included 25 first sessions and 22 follow-ups. The comparison used
a 0.05–0.60 Hz EDR band. Each minute increased the target by 2 breaths/min.
The code below reproduces the protocol-specific median across frequency
rows for each timestamp. It assumes the first target starts at recording
time zero. It intentionally follows the reference protocol without the
fixed-band cone mask.

```python
import numpy as np
from py_crcrsa import crc_assessment, rsa_assessment

def paced_trace(result, values):
    trace = np.full(result.time.shape, np.nan)
    for minute, bpm in enumerate(range(6, 19, 2)):
        target = bpm / 60
        rows = (result.frequencies >= target - 0.04) & (
            result.frequencies <= target + 0.04
        )
        cols = (result.time >= 60 * minute) & (result.time < 60 * (minute + 1))
        if rows.any() and cols.any():
            trace[cols] = np.median(values[np.ix_(rows, cols)], axis=0)
    return trace

# ecg contains the full incremental recording.
crc = crc_assessment(ecg, fs=250, resp_band=(0.05, 0.6))
rsa = rsa_assessment(ecg, fs=250, resp_band=(0.05, 0.6))
paced_crc = paced_trace(crc, crc.crc)
paced_power = paced_trace(rsa, rsa.power)
```

## Scope

Both implementations rejected the same two recordings for poor beat
detection. Missing sessions were excluded from the available count.
The comparison tests reproducibility against related code. It does not
establish clinical accuracy, generalization to other acquisition systems,
or agreement with independently measured respiration. Participant ECGs
and individual reports are excluded from the distribution.
