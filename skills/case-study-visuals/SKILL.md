---
name: "case-study-visuals"
description: Use for case study and explainer videos (disasters, company stories, how things work). Turns a finished script plus a recorded voiceover into a scene plan and motion graphics, then builds and renders them with Hyperframes.
---

# Case Study Visuals

The creator records the voice. This skill makes the visuals: a scene plan first, then motion graphics built from it. The default is motion graphics only. Add face-on-camera segments only if the creator asks.

## Inputs

- The final script. Do not change it.
- The edited voiceover audio, with silences removed. The audio is the master. Every visual follows it.
- A timestamped transcript. Make one if there isn't one. The Hyperframes CLI skill lists a transcribe command; check it with the installed CLI rather than guessing flags. Any timestamped transcript works.
- A source list for the script, if there is one.

If the script or the audio is missing, ask for it. Ask one question at a time.

## Step 1: Facts and rights come first

- Every number, date, name, and place that appears on screen must come from the script or from a source the creator gave you. If it can't be traced, flag it. Don't fill gaps from memory.
- Images and footage must be public domain, Creative Commons, licensed stock, or graphics you make. Never pull random images from search results. Keep a `sources.md` with each asset, its source, and its licence. If you can't tell the licence, write "unknown" and say so.
- For real tragedies and real people, keep the tone respectful. No graphic or shocking imagery. Don't use AI-generated faces or fake photos of real events.
- You can't check a licence or a photo's origin yourself. List them for the creator to confirm.

## Step 2: Write the scene plan

Make a table before building anything:

| # | Time | Spoken line (first few words) | Visual type | On-screen text or data | Asset and source | Status |
|---|------|-------------------------------|-------------|------------------------|------------------|--------|

Rules:
- One idea per scene. Change the visual when the idea changes.
- A visual should explain something, not decorate. If you can't say what a scene shows that the voice doesn't, cut it.
- Mix visual types. Don't use the same type for more than two scenes in a row.
- As a default, avoid holding one still image for more than a few seconds unless that's the point. Add slow movement.
- On-screen text uses the same language and script as the narration unless told otherwise. Check that the font renders correctly, especially if you use Devanagari.

Visual types to choose from:
- **Animated map**: where something happened, how far, which route.
- **Timeline**: dates and sequence.
- **Number counter or bars**: scale, comparison, cost.
- **Diagram or flow**: how a thing works, how a chain of events happened.
- **Archival photo or document**: with slow movement and a short caption. Only if rights are clear.
- **Kinetic text**: a key line or a turning point.
- **Quote card**: a real quote with its source.
- **Chapter card**: a section title, kept short.

## Step 3: Get a yes before building

Show the creator the scene plan. Ask one question: "Approve this, or tell me which scenes to change?" Don't build until they answer. If there is no style yet, ask for one reference image. If there is none, use a clean dark editorial look and say that's what you chose.

## Step 4: Build with Hyperframes

Hyperframes turns HTML, CSS and animations into MP4 video, rendered locally with headless Chrome and FFmpeg. Its own agent skills do the technical work (`/hyperframes` for compositions, `/hyperframes-cli` for the CLI, `/gsap` for animation). Use them. Don't invent a separate rendering method. If they aren't installed, say to run `npx skills add heygen-com/hyperframes`.

- Put the style (colours, fonts, spacing) in one shared file so every scene matches.
- Build and preview scene by scene. Fix lint errors as they come up.
- Render a quick low-resolution draft first. Do the full-quality render after approval.
- Keep graphics light enough for an older laptop: 2D, simple animation, no heavy blur or 3D. If a scene renders slowly, simplify it and say so.

## Step 5: Audio

- The voiceover is the master. Never time-stretch it to fit a visual.
- Music is optional. Only use music the creator has a licence for, and keep it well under the voice. Otherwise skip music and say so.
- Use ffmpeg for the final mix and loudness normalisation.

## Step 6: Revisions

- Re-render only the scenes that were changed.
- Keep a short changes list. Don't change the script, the order, or any claim without saying so.

## What to hand back

1. The approved scene plan.
2. The `sources.md` list, with every unknown licence marked.
3. The rendered file path.
4. A short list of anything unresolved: untraced numbers, unconfirmed licences, slow scenes.

No commentary about your process.

## Don't

- Don't change the script or add facts it doesn't contain.
- Don't use unlicensed footage or images.
- Don't show graphic imagery of real tragedies.
- Don't invent source names, quotes, or statistics.
- Don't claim you watched the final video. You can check frames and render logs, but the creator reviews the finished video.
