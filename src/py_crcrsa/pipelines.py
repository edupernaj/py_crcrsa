"""Single-recording assessments from raw multichannel ECG arrays."""

import numpy as np

from .crc import calculate_crc
from .edr import DEFAULT_RESP_BAND, edr_extraction_simple
from .filtering import filter_ecg
from .postprocessing import edr_postprocessing
from .results import CRCResult, RSAResult
from .rr import calculate_rr_intervals
from .rsa import calculate_rsa


def _prepare_ecg(ecg, fs, resample_fs, resp_band, resp_freq, detection_lead):
    if not np.isfinite(resample_fs) or resample_fs <= 1.2:
        raise ValueError("resample_fs must exceed 1.2 Hz for the 0.6 Hz wavelet grid.")
    if resp_freq is not None and (
        not np.isfinite(resp_freq) or not 0.04 <= resp_freq <= 0.6
    ):
        raise ValueError("resp_freq must be between 0.04 and 0.6 Hz.")

    filtered = filter_ecg(ecg, fs)
    edr, time, selected_hz, details = edr_extraction_simple(
        filtered,
        fs,
        resample_fs,
        detection_lead=detection_lead,
        resp_band=resp_band,
        resp_freq=resp_freq,
    )
    if not 0.04 <= selected_hz <= 0.6:
        raise ValueError(
            "EDR peak outside the 0.04–0.6 Hz summary range. Adjust resp_band or supply resp_freq."
        )

    peaks = details["r_peaks"]
    return {
        "fs": fs,
        "resample_fs": resample_fs,
        "time": time,
        "rr_intervals": calculate_rr_intervals(peaks, time, fs),
        "edr": edr_postprocessing(edr, time),
        "r_peaks": peaks,
        "valid_rr": details["valid_rr"],
        "quality": {
            key: details[key]
            for key in (
                "detection_lead",
                "qrs_polarity",
                "n_usable_leads",
                "rr_valid_fraction",
                "median_rr_ms",
                "median_hr_bpm",
                "resp_band_hz",
            )
        },
        "resp_freq": selected_hz,
        "resp_freq_source": "edr" if resp_freq is None else "supplied",
    }


def crc_assessment(
    ecg: np.ndarray,
    fs: float,
    *,
    resample_fs: float = 4.0,
    resp_band: tuple[float, float] = DEFAULT_RESP_BAND,
    resp_freq: float | None = None,
    detection_lead: int | None = None,
) -> CRCResult:
    """Compute CRC from a raw 3-channel R/M/L or 12-lead ECG, sampled at fs Hz.

    Supply channels by samples or the transpose, with at least 30 seconds of
    finite data. resample_fs sets the wavelet sampling rate. resp_band sets
    the EDR filter and peak search in Hz. By default the recording's dominant
    EDR frequency centers the summary band. Pass resp_freq in Hz to override
    that center. detection_lead is a zero-based index or None for automatic selection.
    """
    signals = _prepare_ecg(ecg, fs, resample_fs, resp_band, resp_freq, detection_lead)
    result = calculate_crc(
        signals["rr_intervals"], signals["edr"], signals["time"], resample_fs
    )
    return CRCResult(
        **signals,
        frequencies=result["freqs"],
        coi=result["coi"],
        crc=result["CRC"],
        coherence=result["wct"],
        phase=result["phase"],
        xwt_method=result["xwt_method"],
        xwt_error=result["xwt_error"],
    )


def rsa_assessment(
    ecg: np.ndarray,
    fs: float,
    *,
    resample_fs: float = 4.0,
    resp_band: tuple[float, float] = DEFAULT_RESP_BAND,
    resp_freq: float | None = None,
    detection_lead: int | None = None,
) -> RSAResult:
    """Compute RR wavelet power using the same ECG preparation as crc_assessment.

    Only RR intervals enter the wavelet transform. The respiratory band is
    centered on the dominant EDR frequency or the supplied resp_freq in Hz.
    """
    signals = _prepare_ecg(ecg, fs, resample_fs, resp_band, resp_freq, detection_lead)
    result = calculate_rsa(signals["rr_intervals"], signals["time"], resample_fs)
    return RSAResult(
        **signals, frequencies=result["freqs"], coi=result["coi"], power=result["power"]
    )
