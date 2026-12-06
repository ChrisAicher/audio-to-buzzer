"""Generate a new synthetic arcade-style demo; no third-party recordings."""
from pathlib import Path
import wave
import numpy as np

RATE = 16000
EVENTS = [(392, 140), (587, 90), (0, 40), (494, 150), (740, 120),
          (0, 80), (554, 90), (831, 100), (659, 180), (0, 60), (988, 220)]


def main():
    chunks = []
    for hz, ms in EVENTS:
        t = np.arange(RATE * ms // 1000) / RATE
        tone = (np.sin(2*np.pi*hz*t) + .25*np.sin(4*np.pi*hz*t)) if hz else np.zeros(len(t))
        envelope = np.minimum(1, np.minimum(t / .005, (len(t)/RATE-t)/.008))
        chunks.append((tone * envelope * 14000).astype('<i2'))
    with wave.open(str(Path(__file__).with_name('arcade.wav')), 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        out.writeframes(np.concatenate(chunks).tobytes())


if __name__ == '__main__':
    main()
