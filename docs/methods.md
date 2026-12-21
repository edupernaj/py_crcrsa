# Signal processing

## From R waves to two aligned signals

1. Filter each ECG lead. The pipeline applies a 50 Hz notch when the sampling
   rate exceeds 100 Hz, a 37 Hz low-pass filter and baseline correction.
2. Select a detection lead and locate R peaks. The recording fails the beat
   quality check if fewer than 80% of RR intervals fall within 250–2500 ms.
   Plausible intervals can still include artifacts or ectopic beats.
3. Estimate respiration from beat-to-beat R-wave amplitudes. Normalize each
   lead robustly, take the median across leads, interpolate and band-pass
   filter. Select the strongest in-band Welch peak unless a target is supplied.
4. Interpolate the accepted RR intervals linearly onto the EDR time grid.
   The default grid has four samples per second. Beat-level HRV uses the
   original intervals instead.

## What the wavelet maps measure

Both transforms use a complex Morlet wavelet with parameter 6 and 12 scales
per octave, covering approximately 0.02–0.60 Hz. At each frequency and time,
let $W_{\mathrm{RR}}$ and $W_{\mathrm{EDR}}$ be the transforms of the
**standardized** signals. The star denotes complex conjugation.

$$
\mathrm{XWT}(s,t) = W_{\mathrm{RR}}(s,t)\,W_{\mathrm{EDR}}^{*}(s,t)
$$

$$
\mathrm{CRC}(s,t) = |\mathrm{XWT}(s,t)|^2\,|\mathrm{WCT}(s,t)|
$$

`WCT` is the coherence array returned by PyCWT. CRC weights shared power by
coherence and can exceed one. It is not a probability. A high value alone
does not establish causality or a direction of physiological influence.
If PyCWT raises its AR(1) estimation warning, the pipeline computes XWT
directly from the two transforms. Inspect `xwt_method` and `xwt_error`.

The RSA pipeline subtracts the mean RR interval while retaining the scale
in milliseconds. The resulting power map has units of ms².

$$
P_{\mathrm{RR}}(s,t) =
\left|\mathrm{CWT}\!\left[\mathrm{RR}-\overline{\mathrm{RR}}\right](s,t)\right|^2
$$

This is local wavelet power, distinct from a power spectral density in ms²/Hz.

## Why the two band settings matter

`resp_band` filters the EDR and limits the peak search. Changing this setting
can change CRC magnitudes even with an identical RR series. The default is
0.08–0.70 Hz. The wavelet grid ends at 0.60 Hz, so an automatically selected
peak above 0.60 Hz raises `ValueError`. Inspect the EDR before narrowing the
search or supplying a known target.

`resp_freq` selects one reference for the recording. The median traces use
available frequency rows from `max(0.04, resp_freq - 0.05)` through
`resp_freq + 0.05` Hz. A target of 0.20 Hz therefore selects 0.15–0.25 Hz.
The traces exclude samples where the cone of influence cannot support the
longest selected period, approximately 6.67 seconds in this example.
The maps retain edge values. Check the number of finite samples before
averaging over time, especially for short recordings or slow breathing.

## Further reading

- [Li et al., A novel dynamic cardiorespiratory coupling quantification method reveals the effect of aging on the autonomic nervous system” Chaos: An Interdisciplinary Journal of Nonlinear Science](https://pubs.aip.org/aip/cha/article-abstract/33/12/123106/2925778/A-novel-dynamic-cardiorespiratory-coupling?redirectedFrom=fulltext) publishes the method this package is based on.
- [Charlton et al., Breathing Rate Estimation From the Electrocardiogram and Photoplethysmogram](https://pubmed.ncbi.nlm.nih.gov/29990026/) reviews respiratory information in cardiovascular signals.
- [Grinsted, Moore and Jevrejeva, Application of the cross wavelet transform and wavelet coherence to geophysical time series](https://doi.org/10.5194/npg-11-561-2004) explains the underlying transforms.
- [Addison, P. S. (2017). The Illustrated Wavelet Transform Handbook: Introductory Theory and Applications in Science, Engineering, Medicine and Finance, Second Edition (2nd ed.). CRC Press](https://doi.org/10.1201/9781315372556)


These references provide methodological background. The weighting and
summary conventions above describe this implementation.
