"""Recording-level outputs. Beat intervals and wavelet samples have separate clocks."""

from dataclasses import dataclass
from typing import Literal

import numpy as np


@dataclass(frozen=True, slots=True)
class TimeDomainHRV:
    """Descriptive RR statistics in milliseconds and their sample counts."""

    mean_rr_ms: float
    sd_rr_ms: float
    rmssd_ms: float
    n_intervals: int
    n_pairs: int


@dataclass(slots=True, kw_only=True, eq=False)
class _ECGResult:
    """Shared ECG measurements, respiratory reference and wavelet coordinates.

    time (s), rr_intervals (ms) and edr share a regular sampling grid.
    r_peaks contains original ECG sample indices. valid_rr marks the intervals
    used for interpolation under the detector's 250–2500 ms plausibility rule.
    frequencies are in Hz and coi contains periods in seconds.
    """

    fs: float
    resample_fs: float
    time: np.ndarray
    rr_intervals: np.ndarray
    edr: np.ndarray
    r_peaks: np.ndarray
    valid_rr: np.ndarray
    quality: dict
    frequencies: np.ndarray
    coi: np.ndarray
    resp_freq: float
    resp_freq_source: Literal["edr", "supplied"]

    @property
    def resp_rate_bpm(self) -> float:
        """Selected respiratory rate in breaths per minute."""
        return 60 * self.resp_freq

    @property
    def beat_rr_ms(self) -> np.ndarray:
        """Original, uninterpolated intervals between successive detections."""
        return np.diff(self.r_peaks) / self.fs * 1000

    @property
    def beat_times_s(self) -> np.ndarray:
        """Timestamp of the second R peak in each beat interval."""
        return self.r_peaks[1:] / self.fs

    def time_domain_hrv(
        self, *, interval_mask: np.ndarray | None = None
    ) -> TimeDomainHRV:
        """Summarize original RR intervals passing the plausibility screen.

        Supply a boolean mask with one entry per interval to exclude additional
        artifacts or select reviewed normal beats. The detector alone does not
        establish normal sinus rhythm. RMSSD uses only adjacent accepted pairs.
        """
        accepted = self.valid_rr
        if interval_mask is not None:
            mask = np.asarray(interval_mask)
            if mask.dtype != np.bool_ or mask.shape != accepted.shape:
                raise ValueError("interval_mask must have one boolean per RR interval.")
            accepted = accepted & mask

        rr = self.beat_rr_ms
        selected = rr[accepted]
        differences = np.diff(rr)[accepted[1:] & accepted[:-1]]
        if differences.size == 0:
            raise ValueError(
                "Time-domain HRV needs two consecutive accepted intervals."
            )
        return TimeDomainHRV(
            mean_rr_ms=float(selected.mean()),
            sd_rr_ms=float(selected.std(ddof=1)),
            rmssd_ms=float(np.sqrt(np.mean(differences**2))),
            n_intervals=selected.size,
            n_pairs=differences.size,
        )

    def _band_median(self, values: np.ndarray) -> np.ndarray:
        """Summarize the fixed respiratory band, masking unreliable edge samples."""
        low = max(0.04, self.resp_freq - 0.05)
        high = self.resp_freq + 0.05
        rows = (self.frequencies >= np.nextafter(low, -np.inf)) & (
            self.frequencies <= np.nextafter(high, np.inf)
        )
        median = np.nanmedian(values[rows], axis=0)
        median[~np.isfinite(self.coi) | (self.coi < 1 / low)] = np.nan
        return median


@dataclass(slots=True, kw_only=True, eq=False)
class CRCResult(_ECGResult):
    """Cardiorespiratory coupling, coherence and phase (radians) by frequency and time."""

    crc: np.ndarray
    coherence: np.ndarray
    phase: np.ndarray
    xwt_method: str
    xwt_error: str | None

    @property
    def energy_crc(self) -> np.ndarray:
        """Time-mean CRC per frequency, including the edges of the recording."""
        return np.nanmean(self.crc, axis=1)

    @property
    def median_crc(self) -> np.ndarray:
        """Median CRC within the respiratory band at each timestamp."""
        return self._band_median(self.crc)

    def plot(self):
        """Return the CRC colormap and frequency profile as a Matplotlib figure."""
        from .plotting import plot_crc_spectrum

        return plot_crc_spectrum(self)


@dataclass(slots=True, kw_only=True, eq=False)
class RSAResult(_ECGResult):
    """RR wavelet power in ms² by frequency and time."""

    power: np.ndarray

    @property
    def median_power(self) -> np.ndarray:
        """Median RR power within the respiratory band at each timestamp."""
        return self._band_median(self.power)
