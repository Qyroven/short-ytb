"""Synthetic PCM fixtures. No acting or camera imports."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import wave

from dub_preview import BEGIN, LAST, RATE, RESUME, STEP, dub, mix


def wav(path, data, rate=RATE):
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, rate, 0, 'NONE', ''))
        out.writeframes(data)
    return path


class TestDub(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.effects = struct.pack('<h', -17) * (RESUME - BEGIN)
        self.foley = wav(self.root / 'effects.wav', self.effects)
        self.voice = struct.pack('<h', 18000) * STEP
        self.line = wav(self.root / 'clip.wav', self.voice)

    def test_sample_boundaries(self):
        data = mix(self.foley, [(i, i, self.line) for i in (740, 1, 501, 360)])
        self.assertEqual(len(data), 2 * LAST * STEP)
        self.assertEqual(data[BEGIN*2:RESUME*2], self.effects)
        for i in (1, 360, 501, 740):
            self.assertEqual(data[(i-1)*STEP*2:i*STEP*2], self.voice)
        self.assertFalse(any(data[2*STEP:2*(BEGIN-STEP)]))

    def test_reject_outside_or_crossing(self):
        for a, b in [(0, 1), (1, 741), (3, 2), (360, 361), (500, 501), (361, 500), (1, 740)]:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                mix(self.foley, [(a, b, self.line)])

    def test_one_sample_too_long(self):
        wav(self.line, self.voice + b'\x01\x00')
        with self.assertRaisesRegex(ValueError, '2401 samples'):
            mix(self.foley, [(360, 360, self.line)])

    def test_broken_foley(self):
        wav(self.foley, self.effects[:-2])
        with self.assertRaisesRegex(ValueError, 'exactly'):
            mix(self.foley, [(1, 1, self.line)])

    def test_format_and_silence(self):
        for rate, data in [(44100, self.voice), (RATE, bytes(10)), (RATE, b'')]:
            wav(self.line, data, rate)
            with self.assertRaises(ValueError):
                mix(self.foley, [(1, 1, self.line)])

    def test_overlapping_voices(self):
        lines = [(2, 3, self.line)] * 2
        with self.assertRaisesRegex(ValueError, 'PCM16 range'):
            mix(self.foley, lines)
        wav(self.line, struct.pack('<h', -8000))
        data = mix(self.foley, lines)
        self.assertEqual(struct.unpack_from('<hh', data, 2*STEP), (-16000, 0))

    def test_output_protected(self):
        out = self.root / 'existing.mp4'
        out.write_bytes(b'saved')
        with self.assertRaises(ValueError):
            dub(out, self.foley, [], out)
        self.assertEqual(out.read_bytes(), b'saved')

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'needs FFmpeg')
    def test_mux(self):
        src, dst = self.root / 'source.mp4', self.root / 'dub.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                        'color=s=32x18:r=20:d=37', '-c:v', 'libx264', src], check=True)
        dub(src, self.foley, [(360, 360, self.line), (501, 501, self.line)], dst)

        def packets(path):
            return subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-map',
                                            '0:v', '-c:v', 'copy', '-f', 'h264', '-'])
        self.assertEqual(packets(src), packets(dst))
        master = dst.with_suffix('.mov')
        dub(src, self.foley, [(360, 360, self.line), (501, 501, self.line)], master)
        self.assertEqual(packets(src), packets(master))
        pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', master, '-map',
                                       '0:a', '-f', 's16le', '-'])
        self.assertEqual(pcm[2*BEGIN:2*RESUME], self.effects)
        audio = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', dst, '-map',
                                         '0:a', '-f', 's16le', '-'])
        for frame in (360, 501):
            self.assertGreater(struct.unpack_from('<h', audio, (2*frame-1)*STEP)[0], 12000)
        self.assertLess(abs(struct.unpack_from('<h', audio, 2*RATE*20)[0]), 100)
