"""One independent streaming detector per Gradio session."""
from math import gcd
import numpy as np
from scipy.signal import resample_poly


def mono_16k(audio, rate):
    samples = audio.astype(np.float32)
    if np.issubdtype(audio.dtype, np.integer):
        samples /= max(np.iinfo(audio.dtype).max, 1)
    if samples.ndim == 2:
        samples = samples.mean(axis=1)
    divisor = gcd(rate, 16000)
    return resample_poly(samples, 16000 // divisor, rate // divisor)


class SpeechMeter:
    def __init__(self):
        self.tail = np.empty(0, dtype=np.float32)
        self.model = None
        self.last = None
        self.unavailable = False

    def process(self, rate, audio):
        if self.unavailable or not len(audio):
            return None
        try:
            if self.model is None:
                from silero_vad_lite import SileroVAD
                self.model = SileroVAD(16000)
            frames = np.concatenate((self.tail, mono_16k(audio, rate)))
            width = self.model.window_size_samples
            end = len(frames) // width * width
            self.tail = frames[end:].copy()
            for start in range(0, end, width):
                self.last = self.model.process(memoryview(frames[start:start + width].data))
            return self.last
        except (ImportError, OSError, RuntimeError, ValueError):
            # Keep the dB meter usable on hosts without native ONNX support.
            self.unavailable = True
            self.model = None
            self.tail = np.empty(0, dtype=np.float32)
            return None
