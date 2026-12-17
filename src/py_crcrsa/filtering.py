import numpy as np
from scipy import signal


def filter_ecg(ecg: np.ndarray, fs: float) -> np.ndarray:
    """Filter raw ECG once and return a channels-by-samples array."""
    ecg = np.asarray(ecg, dtype=float)
    if ecg.ndim != 2 or sum(size in (3, 12) for size in ecg.shape) != 1:
        raise ValueError("Expected exactly one axis with 3 or 12 ECG channels.")
    if not np.isfinite(fs) or fs <= 74:
        raise ValueError("fs must exceed 74 Hz for the 37 Hz low-pass filter.")
    filtered = ecg if ecg.shape[0] in (3, 12) else ecg.T
    if filtered.shape[1] / fs < 30:
        raise ValueError("ECG recording is too short (minimum 30 seconds).")
    if not np.isfinite(filtered).all():
        raise ValueError("ECG contains non-finite values.")

    # Remove mains hum only when the requested notch frequency is representable at this fs.
    if 50.0 < fs / 2.0:
        b_notch, a_notch = signal.iirnotch(50, 40, fs)
        filtered = signal.filtfilt(b_notch, a_notch, filtered, axis=-1)

    # Retain QRS morphology while reducing high-frequency noise.
    b_lowpass, a_lowpass = signal.cheby2(4, 8, 37 / (fs / 2), output="ba")
    filtered = signal.filtfilt(b_lowpass, a_lowpass, filtered, axis=-1)

    # Suppress baseline wander that can obscure the heartbeat detector.
    b_highpass, a_highpass = signal.iirdesign(
        1.2 / (fs / 2), 0.5 / (fs / 2), 1, 20, ftype="butter"
    )
    filtered = signal.filtfilt(b_highpass, a_highpass, filtered, axis=-1)

    if not np.isfinite(filtered).all():
        raise ValueError("ECG filtering produced non-finite values.")
    return filtered
