# Audio to Buzzer

Convert audio into compact embedded buzzer melodies, with WAV simulation, C export and spectral waterfall visualisation.

## Features

- Convert audio to monophonic frequency-duration tables for passive buzzers.
- Export CSV and C headers, using only four bytes per tone segment.
- Reconstruct an audible square-wave WAV directly from the exported table.
- Generate high-resolution SDR-style spectral waterfall comparisons.
- Run offline with minimal dependencies.

## Quick start

Python 3.10+ and NumPy. Install FFmpeg separately for MP3, Opus, FLAC and other compressed formats. A standard 16-bit PCM WAV works without FFmpeg.

```sh
pip install -r requirements.txt
python examples/make_arcade.py
python audio_to_buzzer.py examples/arcade.wav --seconds 10 --out examples/converted
```

Optional spectral waterfall comparison:

```sh
pip install -r requirements-visualisation.txt
python audio_to_buzzer.py examples/arcade.wav --out examples/converted --waterfall
```

## Example

The included example is a newly synthesised original arcade-style demo, not an extract from an existing game or the earlier charger jingle.

- [Input audio](examples/arcade.wav)
- [Reconstructed buzzer audio](examples/converted.wav)
- [CSV table](examples/converted.csv)
- [C header](examples/converted.h)

Use `--waterfall` to generate the comparison image (`examples/converted.png`).

## How it works

Decode to 16 kHz mono; analyse Hann-windowed FFT frames every 10 ms; estimate a spectral peak with interpolation; quantise to musical notes; merge repeated pitches. Export CSV, C and a reconstructed 48 kHz WAV generated exclusively from the table. Frequency zero represents silence. A pair of uint16_t values occupies four bytes (frequency in Hz, duration in 10 ms ticks). No PCM is needed on the microcontroller.

The pitch range is 100–5000 Hz. Conversion is lossy: chords, percussion and vocals may produce incorrect pitches. Waveform preview is an ideal 50% duty square wave, not an acoustic model. A passive buzzer, suitable driver and hardware timer are required for variable pitch. Some embedded players limit the number of segments; the converter warns above 255 but does not silently truncate. No firmware patching, flashing or third-party firmware is included.

## Roadmap

- [ ] **Configurable maximum storage budget (pending):** optimise the frequency-duration table to fit a user-defined byte or segment limit while preserving playback duration and melody as closely as possible.

## Tests

```sh
python -m unittest discover -s tests -v
```

## Licence

The project is released under the [MIT licence](LICENSE). The newly synthesised example is offered under the same terms to the extent rights exist. Use only input audio you are entitled to redistribute.
