"""Get the start and end time of every word in a voiceover.

usage: python scripts/transcribe.py voice.wav [more.wav ...] --out words.json [--model small.en]
Several files are treated as one long recording, in the order given.
"""
import argparse, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

SR = 16000


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


ap = argparse.ArgumentParser()
ap.add_argument("audio", nargs="+")
ap.add_argument("--out", default="words.json")
ap.add_argument("--model", default="small.en")
ap.add_argument("--prompt", default=None, help="names Whisper often gets wrong, separated by commas")
a = ap.parse_args()

model = WhisperModel(a.model, compute_type="int8")
words, offset = [], 0.0
for part, path in enumerate(a.audio, 1):
    audio = read(path)
    segments, _ = model.transcribe(audio, word_timestamps=True, condition_on_previous_text=False,
                                   initial_prompt=a.prompt)
    for s in segments:
        for w in s.words:
            words.append([w.word.strip(), round(offset + float(w.start), 2), round(offset + float(w.end), 2)])
    offset += len(audio) / SR
    print(f"part {part}: {len(audio) / SR:.1f}s")
json.dump(words, open(a.out, "w"), indent=0)
print(f"{len(words)} words saved to {a.out}")
