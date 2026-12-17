"""Run CRC and RSA on two minutes of synthetic three-channel ECG."""

import numpy as np
from py_crcrsa import crc_assessment, rsa_assessment 
from py_crcrsa.plotting import plot_crc_spectrum


def synthetic_ecg(fs: int, breathing_hz: float) -> np.ndarray:
    """Modulate both R-wave amplitude and beat spacing with respiration."""
    signal = np.zeros(120 * fs)
    offsets = np.arange(-round(0.08 * fs), round(0.08 * fs) + 1)
    pulse = np.exp(-0.5 * (offsets / (0.014 * fs)) ** 2)
    beat_s = 0.5
    while beat_s < 119.5:
        respiration = np.sin(2 * np.pi * breathing_hz * beat_s)
        signal[round(beat_s * fs) + offsets] = (1 + 0.3 * respiration) * pulse
        beat_s += 0.9 + 0.04 * respiration
    return np.stack([0.7 * signal, signal, 1.3 * signal])


def main() -> None:
    fs = 250  # ECG samples per second
    target_hz = 12 / 60  # Convert paced breaths per minute to Hz.
    ecg = synthetic_ecg(fs, target_hz)  # Replace with your channels × samples array.

    # Estimate respiration from ECG for CRC. Use the known pacing target for RSA.
    crc = crc_assessment(ecg, fs=fs)
    rsa = rsa_assessment(ecg, fs=fs, resp_freq=target_hz)
    print(f"Estimated breathing rate: {crc.resp_rate_bpm:.1f} breaths/min")
    print(f"RSA reference: {rsa.resp_freq:.2f} Hz ({rsa.resp_freq_source})")

    # Each band median is a time series. Skip masked edges when summarizing it.
    print(f"Median CRC over time: {np.nanmedian(crc.median_crc):.4g}")
    print(f"Median RR wavelet power over time: {np.nanmedian(rsa.median_power):.4g}")

    # Time-domain HRV uses the original beat intervals.
    hrv = crc.time_domain_hrv()
    print(f"Mean RR: {hrv.mean_rr_ms:.1f} ms, RMSSD: {hrv.rmssd_ms:.1f} ms")
    # Uncomment to save the CRC map and frequency profile.
    crc.plot().savefig("crc.png", dpi=150)


if __name__ == "__main__":
    main()
