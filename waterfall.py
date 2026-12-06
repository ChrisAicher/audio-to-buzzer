"""SDR-style spectral comparison; horizontal frequency, vertical time."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from audio_to_buzzer import RATE


def compare(original: np.ndarray, preview: np.ndarray, output: Path) -> None:
    size, hop, nfft = 1024, 160, 4096
    freq = np.fft.rfftfreq(nfft, 1 / RATE)
    mask = freq <= 5000
    fig, axes = plt.subplots(1, 2, figsize=(10, 7), sharey=True,
                             layout='constrained')
    for ax, samples, title in zip(axes, (original, preview), ('Original', 'Buzzer preview')):
        count = max(1, len(samples) // hop)
        padded = np.pad(samples, (size // 2, size // 2))
        window = np.hanning(size)
        mag = np.array([np.abs(np.fft.rfft(padded[i*hop:i*hop+size]*window, nfft))[mask]
                        for i in range(count)])
        db = 20 * np.log10(np.maximum(mag / max(float(mag.max()), 1e-12), 1e-8))
        im = ax.imshow(db, aspect='auto', origin='upper', cmap='inferno',
                       vmin=-65, vmax=0, extent=(0, freq[mask][-1], count*hop/RATE, 0))
        ax.set(title=title, xlabel='Frequency (Hz)')
    axes[0].set_ylabel('Time (s)')
    fig.colorbar(im, ax=axes, label='Relative magnitude (dB)')
    fig.suptitle('Audio-to-buzzer spectral comparison')
    fig.savefig(output, dpi=220)
    plt.close(fig)
