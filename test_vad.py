import unittest
from unittest.mock import patch
import numpy as np
from vad import SpeechMeter, mono_16k


class VadTest(unittest.TestCase):
    def test_silent_stereo(self):
        audio = np.zeros((24000, 2), dtype=np.int16)
        self.assertEqual(len(mono_16k(audio, 48000)), 8000)
        meter = SpeechMeter()
        self.assertLess(meter.process(48000, audio), .1)
        self.assertEqual(len(meter.tail), 8000 % 512)
        self.assertIsNone(SpeechMeter().last)

    def test_native_failure(self):
        with patch("silero_vad_lite.SileroVAD", side_effect=OSError):
            self.assertIsNone(SpeechMeter().process(16000, np.ones(512)))
