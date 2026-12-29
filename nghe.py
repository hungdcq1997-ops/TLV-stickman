"""Chép lời có mốc giây từng chữ, để đặt SCENES và CAPS.  nghe.py <tiếng hoặc video>"""
import subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], stdin=subprocess.DEVNULL, capture_output=True, check=True).stdout
for s in WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8).transcribe(np.frombuffer(raw, np.float32), language="vi", word_timestamps=True, beam_size=2)[0]:
    print(f"{s.start:.2f}-{s.end:.2f}", " ".join(f"{w.word.strip()}[{w.start:.2f}]" for w in s.words), flush=True)
