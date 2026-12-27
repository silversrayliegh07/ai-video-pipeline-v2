"""Mix a voiceover with music and sound effects. The voice itself is never changed.

usage: python scripts/mix_audio.py project.json

- every sound effect is kept under the voice at that moment
- music goes quieter while the voice is speaking, and only plays where you ask for it
- a very low room tone runs under everything, so the video is never fully silent
See examples/project.json for the settings.
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000
cfg_path = sys.argv[1]
cfg = json.load(open(cfg_path)); root = os.path.dirname(os.path.abspath(cfg_path))
path = lambda p: p if os.path.isabs(p) else os.path.join(root, p)
gain = lambda db: 10 ** (db / 20)


def load(p, start=0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start)] + (["-t", str(dur)] if dur else []) + \
          ["-i", path(p), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def level(x):
    return 20 * np.log10(max(float(np.sqrt((x ** 2).mean())) if len(x) else 0, 1e-6))


def loudest(x, w=int(.05 * SR)):
    if len(x) <= w:
        return 1e-6
    return max(float(np.sqrt((x[i:i + w] ** 2).mean())) for i in range(0, len(x) - w, w // 2))


vo = load(cfg["voice"]); total = len(vo) / SR + cfg.get("tail", 0); N = int(total * SR)
voice = np.zeros((N, 2), np.float32); voice[:min(len(vo), N)] = vo[:N]
mono = np.abs(voice).mean(1); extra = np.zeros_like(voice)


def add(x, t):
    i = int(t * SR); n = min(len(x), N - i)
    if i >= 0 and n > 0:
        extra[i:i + n] += x[:n]


for s in cfg.get("sfx", []):
    x = load(s["file"], 0, s.get("max", 3.0)); peak = np.abs(x).max()
    first = np.where(np.abs(x).max(1) > .04 * peak)[0]
    if len(first):
        x = x[max(first[0] - int(.004 * SR), 0):]        # cut silence at the start so the hit lands on time
    fade = min(int(.2 * SR), len(x)); x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    t = s["t"]; v = loudest(mono[int(max(t - .3, 0) * SR):int((t + 1.2) * SR)])
    v = v if v > 1e-3 else gain(-24)                     # nobody is speaking: use a normal voice level instead
    add(x * (v * gain(s.get("under_voice_db", -6)) / max(loudest(np.abs(x).mean(1)), 1e-6)), t)

for m in cfg.get("music", []):
    L = int((min(m["to"], total) - m["from"]) * SR); x = load(m["file"])
    if len(x) < L:
        x = np.tile(x, (L // len(x) + 1, 1))
    x = x[:L] * gain(m.get("level_db", -32) - level(x[:L])); f = min(int(2.5 * SR), L // 3)
    x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    w = int(.25 * SR); i = int(m["from"] * SR)
    env = np.convolve(mono[i:i + L], np.ones(w) / w, "same")
    x *= (1 - m.get("duck", .45) * np.clip(env / .03, 0, 1))[:L, None].astype(np.float32)
    add(x, m["from"])

r = np.random.default_rng(1); room = np.cumsum(r.normal(0, 1e-3, (N, 2)), 0)
k = 4800; c = np.cumsum(np.vstack([np.zeros((k, 2)), room, np.zeros((k, 2)) + room[-1]]), 0)
room = room - (c[k:k + N] - c[:N]) / k
room *= gain(cfg.get("room_db", -58)) / max(float(np.sqrt((room ** 2).mean())), 1e-9)
mix = (voice + extra + room).astype(np.float32); out = path(cfg.get("out", "mix.wav"))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                "-af", "alimiter=limit=0.98:attack=3:release=80:level=0", out], input=mix.tobytes(), check=True)
print(f"{total:.1f}s, peak {np.abs(mix).max():.2f} -> {out}")
