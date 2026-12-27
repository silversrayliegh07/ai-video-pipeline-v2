"""Draw captions on a video, timed to the voiceover words.

usage: python scripts/captions.py in.mp4 words.json phrases.txt out.mp4 --font MyFont.ttf

phrases.txt has one caption per line:   text | highlighted words | y position
The y position is set per line, so a caption never has to sit on a face.
The words must be in the same order as the voiceover. The script stops if they don't match.
"""
import argparse, json, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WHITE, YELLOW, DARK = (255, 255, 255, 255), (255, 216, 74, 255), (18, 14, 26, 255)


def clean(s):
    return "".join(c for c in s.lower() if c.isalnum())


def load_phrases(words_path, phrases_path, default_y):
    words = []
    for w, a, b in json.load(open(words_path)):       # Whisper splits some words ("9" + ".4"), join them again
        if w.startswith(("-", ".")) and words:
            words[-1][0] += w; words[-1][2] = b
        else:
            words.append([w, a, b])
    out, i = [], 0
    for line in open(phrases_path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        text, key, y = ([p.strip() for p in line.split("|")] + ["", ""])[:3]
        n = len(text.split()); got = "".join(clean(w[0]) for w in words[i:i + n])
        if got != clean(text):
            raise SystemExit(f"caption doesn't match the voice: '{text}' vs {[w[0] for w in words[i:i + n]]}")
        out.append(dict(text=text, key=key, y=int(y or default_y), a=words[i][1], b=words[i + n - 1][2])); i += n
    for p, q in zip(out, out[1:]):                      # hold a caption over short gaps, drop it in long ones
        p["end"] = q["a"] if q["a"] - p["b"] < .45 else p["b"] + .22
    if out:
        out[-1]["end"] = out[-1]["b"] + .5
    return out


def font(path, size, weight):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([weight])               # only variable fonts have a weight setting
    except (OSError, NotImplementedError):
        pass
    return f


def make(text, key, font_path, size, max_w, weight):
    f = font(font_path, size, weight)
    while f.getlength(text) > max_w and f.size > 20:
        f = font(font_path, f.size - 3, weight)
    w, h = int(f.getlength(text)) + 120, int(size * 2.4)
    im = Image.new("RGBA", (w, h)); soft = Image.new("L", (w, h), 0)
    ImageDraw.Draw(soft).text((60, h // 2 + 7), text, font=f, fill=255, anchor="lm", stroke_width=12)
    im.paste((0, 0, 0, 255), (0, 0), soft.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .55)))
    d = ImageDraw.Draw(im)
    d.text((60, h // 2), text, font=f, fill=WHITE, anchor="lm", stroke_width=10, stroke_fill=DARK)
    if key and key in text:
        before = text[:text.index(key)]
        d.text((60 + f.getlength(before), h // 2), key, font=f, fill=YELLOW, anchor="lm")
        d.text((60, h // 2), before, font=f, fill=WHITE, anchor="lm")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)


def draw(frame, t, phrases, sprites):
    H, W = frame.shape[:2]
    for p, c in zip(phrases, sprites):
        a, b = p["a"] - .03, p["end"] - .03
        if not a <= t < b:
            continue
        x = min(1, (t - a) / .13); q = x - 1; s = .82 + .18 * (q * q * (2.4 * q + 1.4) + 1)      # small pop
        im = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = im.shape[:2]
        X, Y = (W - w) // 2, int(np.clip(p["y"] - h // 2, 0, H - h)); x0 = max(0, -X); w0 = min(w, W - X)
        region = frame[Y:Y + h, X + x0:X + w0].astype(np.float32)
        m = im[:, x0:w0, 3:].astype(np.float32) / 255 * min(1, .4 + x * 1.2)
        region += (im[:, x0:w0, :3] - region) * m
        frame[Y:Y + h, X + x0:X + w0] = region.astype(np.uint8)
    return frame


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for n in ("video", "words", "phrases", "out"):
        ap.add_argument(n)
    ap.add_argument("--font", required=True, help="a .ttf or .otf file, a heavy weight works best")
    ap.add_argument("--size", type=int, default=88)
    ap.add_argument("--weight", type=int, default=900, help="used only if the font file is a variable font")
    a = ap.parse_args()
    v = cv2.VideoCapture(a.video); fps = v.get(cv2.CAP_PROP_FPS)
    W, H = int(v.get(3)), int(v.get(4))
    phrases = load_phrases(a.words, a.phrases, int(H * .78))
    sprites = [make(p["text"], p["key"], a.font, a.size, int(W * .86), a.weight) for p in phrases]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-i", a.video, "-map", "0:v", "-map", "1:a?", "-c:a", "copy",
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out],
                          stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, f = v.read()
        if not ok:
            break
        ff.stdin.write(cv2.cvtColor(draw(f, i / fps, phrases, sprites), cv2.COLOR_BGR2RGB).tobytes()); i += 1
    ff.stdin.close(); ff.wait(); print(f"{len(phrases)} captions on {i} frames -> {a.out}")
