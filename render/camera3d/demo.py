"""One camera move past three cards, with no cuts.   usage: python demo.py out.mp4"""
import subprocess, sys
import cv2, numpy as np
from engine import Scene, Tex, V, rot, spl

FPS, LENGTH = 30, 5


def card(text, colour):
    im = np.zeros((600, 900, 3), np.uint8) + np.array(colour, np.uint8)
    cv2.rectangle(im, (12, 12), (887, 587), (255, 255, 255), 14)
    cv2.putText(im, text, (150, 350), cv2.FONT_HERSHEY_DUPLEX, 5, (255, 255, 255), 16, cv2.LINE_AA)
    return Tex(im)


sky = np.linspace((250, 190, 120), (200, 225, 255), 256).astype(np.uint8)[:, None].repeat(256, 1)
sky, cards = Tex(np.ascontiguousarray(sky)), [card("ONE", (60, 60, 220)), card("TWO", (200, 120, 40)), card("THREE", (90, 160, 40))]
#             time  camera x y z    looks at x y z   roll
camera = spl([[0.0, -1, 0, -9, -1, 0, 10, 0], [1.6, 2.4, .5, 3, 3, 0, 20, -4],
              [3.2, -2.4, -.5, 15, -2, 0, 30, 4], [5.0, 0, 0, 23, 0, 0, 34, 0]])
S = Scene(1080, 1920)
ff = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r {FPS} -i - -c:v libx264 -crf 18 "
                      f"-pix_fmt yuv420p {sys.argv[1]}".split(), stdin=subprocess.PIPE)
for i in range(FPS * LENGTH):
    k = camera(i / FPS); S.cam(k[:3], k[3:6], k[6])
    S.card(sky, S.C + V(0, 0, 390), 900, 900, edge=0, bias=-50)
    for n, (tex, x) in enumerate(zip(cards, (-1.8, 1.8, 0))):
        S.card(tex, (x, 0, n * 17), 6, R=rot(yaw=-8 if x < 0 else 8 if x else 0))
    ff.stdin.write(cv2.cvtColor(S.render(), cv2.COLOR_BGR2RGB).tobytes())
ff.stdin.close(); ff.wait()
