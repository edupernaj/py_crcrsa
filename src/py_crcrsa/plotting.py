import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from .results import CRCResult


def plot_crc_spectrum(result: CRCResult) -> Figure:
    """Plot a CRCResult and its time-mean CRC on a shared frequency axis.

    Shading marks values below the cone-of-influence boundary. The profile
    includes all finite timestamps, matching the pipeline's energy_crc.
    """
    crc = result.crc
    freqs = result.frequencies
    coi = result.coi
    time_s = result.time

    fig, (map_ax, profile_ax) = plt.subplots(
        1, 2, sharey=True, width_ratios=(4, 1), figsize=(10, 4), layout="constrained"
    )
    mesh = map_ax.pcolormesh(time_s, freqs, crc, shading="auto", cmap="viridis")
    fig.colorbar(mesh, ax=map_ax, label="CRC")
    lower, upper = freqs.min(), freqs.max()
    boundary_hz = np.divide(1.0, coi, out=np.full_like(coi, np.inf), where=coi > 0)
    map_ax.fill_between(
        time_s, lower, np.clip(boundary_hz, lower, upper), color="white", alpha=0.25
    )
    map_ax.plot(time_s, boundary_hz, color="white", linestyle="--", linewidth=1)
    map_ax.set(
        title="Cardiorespiratory coupling",
        xlabel="Time [s]",
        ylabel="Frequency [Hz]",
        ylim=(lower, upper),
    )
    profile_ax.plot(result.energy_crc, freqs)
    profile_ax.set(title="Frequency profile", xlabel="Time-mean CRC")
    return fig
