import csv
import tempfile
import unittest
import wave
from pathlib import Path
import numpy as np
from audio_to_buzzer import extract, save, RATE


class ConverterTests(unittest.TestCase):
    def test_silence(self):
        self.assertEqual(extract(np.zeros(RATE)), [(0, 100)])

    def test_pitch_and_duration(self):
        x = .5 * np.sin(2*np.pi*440*np.arange(RATE)/RATE)
        table = extract(x)
        self.assertEqual(table, [(440, 100)])
        with tempfile.TemporaryDirectory() as tmp:
            stem = Path(tmp)/'tone'
            save(table, stem)
            with wave.open(str(stem.with_suffix('.wav')), 'rb') as w:
                self.assertEqual(w.getnframes(), 48000)
                self.assertEqual(w.getnchannels(), 1)
            with stem.with_suffix('.csv').open() as f:
                self.assertEqual(list(csv.reader(f))[1], ['440', '100'])

    def test_invalid_table(self):
        with self.assertRaises(ValueError):
            save([(10, 100)], Path('invalid'))


if __name__ == '__main__':
    unittest.main()
