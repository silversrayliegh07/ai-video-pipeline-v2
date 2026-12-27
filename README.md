# ai-video-pipeline-v2

This is how I make YouTube videos with Claude Code. I start with a script and a voice recording. The scripts here turn them into a finished video with captions, camera moves and mixed sound.

This repo has only code and templates. There is no footage, music, voice recording or finished video in it, so you need to bring your own.

## The steps

1. **Script and voice.** The voice recording comes first. Its speed and sound are never changed.
2. **Word timings.** `transcribe.py` finds the start and end time of every word.
3. **Scene plan.** Claude Code plans what is on screen for each line. I approve the plan before anything is built.
4. **Picture.** There are three ways to make it:
   - Hyperframes, for motion graphics. `skills/case-study-visuals` tells Claude Code how to plan and build them.
   - `render/html`, a small renderer that films any animated web page frame by frame.
   - `render/camera3d`, which flies one camera past images and video frames with no cuts.
5. **Captions.** `captions.py` puts the words on screen in time with the voice. You choose the position of each line, so captions don't cover faces.
6. **Sound.** `mix_audio.py` adds music and sound effects and keeps them quieter than the voice.
7. **Check.** `finish.sh` joins picture and sound, then checks the size, loudness and black gaps. `contact_sheet.py` puts frames from the whole video on one image.

## Tools

- **Claude Code** writes and runs the code
- **[Hyperframes](https://github.com/heygen-com/hyperframes)** turns HTML into video
- **ffmpeg** reads, joins and exports video and sound
- Python (faster-whisper, OpenCV, Pillow, NumPy, SciPy), Node.js and Chrome

## How to run it

You need Python 3.10+, Node.js 22+, ffmpeg, Chrome and gcc. I run it on Linux. On Windows, use WSL.

```bash
pip install -r requirements.txt
npx skills add heygen-com/hyperframes     # only for Hyperframes videos
```

To use the scene planning skill, copy `skills/case-study-visuals` into `~/.claude/skills/`.

Try the two renderers. They need no footage:

```bash
node render/html/render.mjs example.html 0 4 title.mp4

cd render/camera3d
gcc -O3 -march=native -ffast-math -shared -fPIC ras.c -o ras.so -lm
python demo.py ../../picture.mp4
cd ../..
```

Then make a video with your own voice file:

```bash
python scripts/transcribe.py voice.wav --out words.json
python scripts/captions.py picture.mp4 words.json phrases.txt captioned.mp4 --font YourFont.ttf
python scripts/mix_audio.py project.json
bash scripts/finish.sh captioned.mp4 mix.wav final.mp4
python scripts/contact_sheet.py final.mp4 sheet.jpg
```

Copy `phrases.txt` and `project.json` from `examples/` and change them for your video. The words in `phrases.txt` must match your voice recording.

## My part

I pick the topics, work on the scripts, supply the voice, and choose the clips, music and sound effects. I also set the style rules, like "one moving camera, no cuts" and "sound effects stay under the voice". I review each version and tell Claude Code what to fix.

Claude Code wrote most of the code here from my direction.
