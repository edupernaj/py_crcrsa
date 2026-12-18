from dataclasses import replace

import numpy as np
import pytest

from py_crcrsa import CRCResult, RSAResult, crc_assessment, rsa_assessment


@pytest.fixture(scope="module")
def ecg():
    """Synthetic R waves with amplitude and interval modulation at 0.2 Hz."""
    fs = 250
    signal = np.zeros(120 * fs)
    offsets = np.arange(-20, 21)
    pulse = np.exp(-0.5 * (offsets / 3.5) ** 2)
    beat = 0.5
    while beat < 119.5:
        modulation = np.sin(2 * np.pi * 0.2 * beat)
        signal[round(beat * fs) + offsets] = (1 + 0.3 * modulation) * pulse
        beat += 0.9 + 0.04 * modulation
    return np.linspace(0.7, 1.3, 12)[:, None] * signal


@pytest.mark.parametrize("channels", [3, 12])
def test_automatic_frequency_and_override(ecg, channels, monkeypatch):
    raw = ecg[:channels]
    crc = crc_assessment(raw, fs=250)
    rsa = rsa_assessment(raw, fs=250)
    assert isinstance(crc, CRCResult)
    assert isinstance(rsa, RSAResult)
    for result in (crc, rsa):
        assert result.quality["resp_band_hz"] == (0.08, 0.7)
        assert result.resp_freq_source == "edr"
        assert result.resp_freq == pytest.approx(0.2, abs=0.01)
        assert result.resp_rate_bpm == pytest.approx(12, abs=0.6)
        assert result.beat_rr_ms.size == result.r_peaks.size - 1
        np.testing.assert_array_equal(result.beat_times_s, result.r_peaks[1:] / 250)
    np.testing.assert_array_equal(crc.rr_intervals, rsa.rr_intervals)
    assert crc.time_domain_hrv() == rsa.time_domain_hrv()
    assert crc.crc.shape == rsa.power.shape == (crc.frequencies.size, crc.time.size)
    assert np.isnan(crc.median_crc[0]) and np.isnan(rsa.median_power[0])

    def unexpected_estimation(*args):
        pytest.fail("A supplied target should bypass frequency estimation.")

    monkeypatch.setattr("py_crcrsa.edr._estimate_resp_frequency", unexpected_estimation)
    fixed = crc_assessment(raw.T, fs=250, resp_freq=0.3)
    fixed_rsa = rsa_assessment(raw, fs=250, resp_freq=0.3)
    for result in (fixed, fixed_rsa):
        assert result.resp_freq_source == "supplied"
        assert result.resp_freq == 0.3
    np.testing.assert_array_equal(fixed.crc, crc.crc)
    np.testing.assert_array_equal(fixed_rsa.power, rsa.power)
    assert np.nanmedian(crc.median_crc) > np.nanmedian(fixed.median_crc)
    assert np.nanmedian(rsa.median_power) > np.nanmedian(fixed_rsa.median_power)


def test_hrv_preserves_gaps_between_intervals(ecg):
    result = replace(
        crc_assessment(ecg, fs=250),
        r_peaks=np.array([0, 200, 425, 1125, 1375, 1675]),
        valid_rr=np.array([True, True, False, True, True]),
    )
    np.testing.assert_allclose(result.beat_rr_ms, [800, 900, 2800, 1000, 1200])
    hrv = result.time_domain_hrv()
    assert (hrv.n_intervals, hrv.n_pairs) == (4, 2)
    assert hrv.mean_rr_ms == pytest.approx(975)
    assert hrv.sd_rr_ms == pytest.approx(np.std([800, 900, 1000, 1200], ddof=1))
    assert hrv.rmssd_ms == pytest.approx(np.sqrt((100**2 + 200**2) / 2))
    masked = result.time_domain_hrv(interval_mask=[True, True, True, False, True])
    assert masked.rmssd_ms == pytest.approx(100)
    with pytest.raises(ValueError, match="consecutive"):
        result.time_domain_hrv(interval_mask=[True, False, True, False, True])


def test_input_limits(ecg):
    with pytest.raises(ValueError, match="3 or 12"):
        crc_assessment(ecg[:1], 250)
    with pytest.raises(ValueError, match="short"):
        crc_assessment(ecg[:, :100], 250)
    with pytest.raises(ValueError, match="resp_freq"):
        crc_assessment(ecg, 250, resp_freq=np.nan)
    with pytest.raises(ValueError, match="non-finite"):
        crc_assessment(np.full_like(ecg, np.nan), 250)
    with pytest.raises(ValueError, match="R peaks"):
        crc_assessment(np.zeros_like(ecg), 250)
