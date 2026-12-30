#!/usr/bin/env python3
"""Word-level timing for the supplied narration (faster-whisper large-v3-turbo)."""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parent.parent
model = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=7)
t0 = time.time()
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "audio" / "vo_raw.wav"), "-ac", "1", "-ar", "16000",
                      "-f", "f32le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32).copy()
print("audio samples", len(audio), "=", round(len(audio) / 16000, 2), "s", flush=True)
segments, info = model.transcribe(audio, word_timestamps=True, vad_filter=False,
                                  language="en", beam_size=5, condition_on_previous_text=True)
words, segs = [], []
for s in segments:
    segs.append({"t": round(s.start, 2), "e": round(s.end, 2), "text": s.text})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
    for w in s.words:
        words.append({"w": w.word, "t": round(w.start, 3), "e": round(w.end, 3)})
(ROOT / "time" / "whisper.json").write_text(json.dumps(words, ensure_ascii=False))
(ROOT / "time" / "whisper_segments.json").write_text(json.dumps(segs, ensure_ascii=False, indent=1))
print("words", len(words), "in", round(time.time() - t0, 1), "s", flush=True)
