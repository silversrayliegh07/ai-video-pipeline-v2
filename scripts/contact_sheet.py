"""Put frames from a video on one image, so the whole edit can be checked at a glance.

usage: python scripts/contact_sheet.py video.mp4 sheet.jpg [--every 2] [--cols 8]
"""
import argparse
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--every", type=float, default=2, help="seconds between frames")
ap.add_argument("--cols", type=int, default=8)
ap.add_argument("--width", type=int, default=240)
a = ap.parse_args()

v = cv2.VideoCapture(a.video); fps = v.get(cv2.CAP_PROP_FPS); n = int(v.get(cv2.CAP_PROP_FRAME_COUNT)); tiles = []
for t in np.arange(0, n / fps, a.every):
    v.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps)); ok, f = v.read()
    if not ok:
        break
    f = cv2.resize(f, (a.width, int(a.width * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.putText(f, f"{t:.1f}", (6, 22), 0, .6, (0, 0, 0), 4); cv2.putText(f, f"{t:.1f}", (6, 22), 0, .6, (0, 255, 255), 1)
    tiles.append(f)
while len(tiles) % a.cols:
    tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(a.out, np.vstack([np.hstack(tiles[i:i + a.cols]) for i in range(0, len(tiles), a.cols)]))
print(f"{a.out}")
