"""Convert audio to a monophonic buzzer table and render that table as WAV.
Requires numpy; FFmpeg is needed for formats other than 16-bit PCM WAV.
"""
import argparse
import math
import csv
import itertools
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

RATE = 16000
TICK_MS = 10
MIN_HZ, MAX_HZ = 100, 5000


def load_audio(path: Path, seconds: float) -> np.ndarray:
    if shutil.which('ffmpeg'):
        raw = subprocess.check_output([
            'ffmpeg', '-v', 'error', '-i', str(path), '-t', str(seconds),
            '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'
        ])
        return np.frombuffer(raw, dtype='<f4').copy()
    with wave.open(str(path), 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('Without FFmpeg, use 16-bit PCM WAV.')
        sr, channels = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(round(seconds * sr)), dtype='<i2')
    if not len(x):
        return np.empty(0)
    x = x.reshape(-1, channels).mean(axis=1) / 32768
    return np.interp(np.arange(0, len(x), sr / RATE), np.arange(len(x)), x)


def extract(x: np.ndarray) -> list[tuple[int, int]]:
    hop, size, nfft = RATE // 100, RATE * 6 // 100, 8192
    count = len(x) // hop
    if not count:
        return []
    padded = np.pad(x, (size // 2, size // 2))
    window = np.hanning(size)
    bins = np.fft.rfftfreq(nfft, 1 / RATE)
    valid = (bins >= MIN_HZ) & (bins <= MAX_HZ)
    gate = max(1e-5, np.max(np.abs(x)) * 0.012)
    pitches = []
    for i in range(count):
        chunk = x[i * hop:(i + 1) * hop]
        if np.sqrt(np.mean(chunk ** 2)) < gate:
            pitches.append(0)
            continue
        start = i * hop + hop // 2
        frame = padded[start:start + size]
        mag = np.abs(np.fft.rfft((frame - frame.mean()) * window, nfft))
        score = mag / np.sqrt(np.maximum(bins, MIN_HZ) / MIN_HZ)
        k = int(np.argmax(np.where(valid, score, 0)))
        a, b, c = np.log(np.maximum(mag[k-1:k+2], 1e-12))
        denom = a - 2*b + c
        delta = np.clip(0.5*(a-c)/denom, -.5, .5) if denom else 0
        hz = (k + delta) * RATE / nfft
        note = round(69 + 12*np.log2(hz / 440))
        pitches.append(int(np.clip(round(440 * 2**((note-69)/12)), MIN_HZ, MAX_HZ)))
    clean = pitches.copy()
    for i in range(1, len(pitches)-1):
        if pitches[i] and pitches[i-1] == pitches[i+1] != 0:
            clean[i] = pitches[i-1]
    table = []
    for hz, group in itertools.groupby(clean):
        ticks = sum(1 for _ in group)
        while ticks:
            length = min(ticks, 65535)
            table.append((hz, length))
            ticks -= length
    return table


def save(table: list[tuple[int, int]], stem: Path) -> None:
    if not table or any(not (f == 0 or MIN_HZ <= f <= MAX_HZ) or not 1 <= t <= 65535 for f,t in table):
        raise ValueError('Invalid or empty frequency table')
    with stem.with_suffix('.csv').open('w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['frequency_hz', 'duration_ticks_10ms'])
        writer.writerows(table)
    rows = '\n'.join(f'    {{{f}, {t}}},' for f, t in table)
    stem.with_suffix('.h').write_text(
        '#include <stdint.h>\n\n'
        '// Frequency in Hz, duration in 10 ms ticks. 0 Hz = silence.\n'
        'static const uint16_t melody[][2] = {\n' + rows + '\n};\n')
    sr = 48000
    with wave.open(str(stem.with_suffix('.wav')), 'wb') as out:
        out.setparams((1, 2, sr, 0, 'NONE', 'not compressed'))
        for hz, ticks in table:
            t = np.arange(ticks * sr // 100) / sr
            signal = np.where((t * hz) % 1 < .5, 12000, -12000) if hz else np.zeros(len(t))
            out.writeframes(signal.astype('<i2').tobytes())
    print(f'{len(table)} segments, {sum(t for _, t in table)/100:.2f} s')
    if len(table) > 255:
        print('Warning: more than 255 segments; split or simplify for the C4.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--seconds', type=float, default=10)
    parser.add_argument('--out', type=Path, default=Path('buzzer'))
    parser.add_argument('--waterfall', action='store_true', help='Save an optional spectral comparison (requires matplotlib)')
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error('--seconds must be positive')
    audio = load_audio(args.input, args.seconds)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    save(extract(audio), args.out)
    if args.waterfall:
        from waterfall import compare
        compare(audio, load_audio(args.out.with_suffix(".wav"), args.seconds),
                args.out.with_suffix(".png"))
