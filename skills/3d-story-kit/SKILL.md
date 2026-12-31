---
name: 3d-story-kit
description: Makes short 3D cartoon videos (vertical Shorts and Reels, or widescreen) from a story, with characters that blink and talk, music and sound effects, using free three.js code instead of paid video tools. Use when someone wants a 3D animated story, cartoon video, kids' story video or animated Short made from scratch.
---

# 3D Story Kit

Makes 3D cartoon videos with three.js in a headless browser. No GPU and no paid video tool is needed. Reply in the user's language.

## Workflow
0. Copy the `kit` folder next to this file into the working folder, and work only in that copy. All paths below are inside it.
1. If the story is missing, ask one short question: who is it about, and vertical or widescreen? Otherwise start.
2. Write the story and the narration text. Show the user the narration before building.
3. Set `width`, `height`, `seconds` and `sounds` in `project.json`.
4. Design new characters in `src/actors.js`. Pebble is a demo: do not ship it as the user's character.
5. Write the shots in `src/story.js`.
6. Sound, before timing the shots. Default: write `script.txt` and run `npm run speak`. It uses free offline voices and prints the exact time of every line; use those times in `src/story.js`. Give each character its own voice, and tell the user it is a computer voice. For expressive Hindi, Marathi or other Indian voices, run `npm run act` (way B under Voices). If the user has a recording, run `python3 tools/voice.py file.mp3` instead. Do not use a paid voice service unless the user asks for it.
7. Run `npm run sheet`, look at `out/sheet.jpg`, fix what is wrong, and show it to the user.
8. Render with `npm run video` only after the user agrees. Then send `out/video.mp4`.

## Setup
In the copied folder: `npm install`, then `npx playwright install chromium` if no browser is found. If that download is blocked, look for a Chromium or Playwright already on the machine; `tools/render.mjs` also tries `/opt/npm-tools`. Python needs numpy and scipy.

## Engine (`src/engine.js`, import only)
- `shoot({name,cam,base,blur,t,u})` draws a frame. `cam` is `{p:[x,y,z],l:[x,y,z],f}`: position, look-at point, vertical field of view. `base` is that shot's average camera. The blurred backdrop is drawn once per `name`, so every new camera position needs a new name.
- `words(text,x,y,size,colour,scale,rotation)`: x and y run from 0 to 1. Call it after `shoot`.
- `keys(t,[[time,value],...])` for quick eye darts, `ease`, `back` (pop with overshoot), `lerp`, `blinks(t,[times])`, `voice(t,'name')` for that speaker's mouth, `LINES` (every line's `who`, `start`, `end`, `text`).
- Building blocks: `mesh`, `ball`, `tube`, `eye`, `M` (material), `cvT` (texture painted on a canvas), `table`. Add characters and props to `ACTORS`.

## What makes it look good
- Big eyes, visible blinks every 2 to 3 seconds, and a small squash when something lands.
- One clear action per shot. Change the shot every 2 to 6 seconds.
- Portrait shots need the camera about 7 to 10 units away for a character about 2 units tall. Landscape can be closer.
- Face parts sit on the body with a `surf(x,y)` function. Lift flat shapes by about 0.04 so the body does not cut through them.
- Keep words out of the bottom fifth and the right edge of vertical videos, where the app's buttons are.
- Hide what is not in the shot with `.visible=false`.

## Voices
Two free ways. Ask which one if the user has not said; for Marathi or another Indian language other than Hindi, only B works.

**A. Quick voices, made here.** `npm run speak`. Calm: they do not whisper, laugh or shout. `python3 tools/speak.py --voices` lists them. The first letter is the language (a American, b British, h Hindi, e Spanish, f French, i Italian, p Portuguese), the second is f or m. `pebble = am_puck 1.1 pitch=3` sets speed and pitch. Write Hindi in Devanagari, English words too (Claude = क्लॉड).

**B. Expressive voices, also made here.** `npm run act`. Best for Hindi and Marathi reels. No graphics card, account or ZIP is needed. Read `colab/README.md` for the voices and how to write lines, then:
1. Write `script.txt` in that format (`mirchi = Charvi hi pitch=3`) and show it to the user.
2. Run `npm run act` in the background and check on it. The first run downloads about 5.5 GB. Then one second of speech takes about 12 seconds, so 40 seconds of lines take about 8 minutes. If it stops, run it again: finished lines are kept. Do not render video at the same time.
3. Send the user `voice.mp3` and ask if every line is right, before you build the shots.
4. Line not right? Change its words or voice and run it again: only that line is made. For another try at the same words, run `npm run act -- 2` (all lines, take 2).
5. Time the shots to the printed times.

If this machine has less than 7 GB of memory or cannot reach github.com, the user can make the same voices in [Google Colab](https://colab.research.google.com/github/Ravinnpawar/3d-story-kit/blob/main/skills/3d-story-kit/kit/colab/cartoon_voices.ipynb) and give you the ZIP: `python3 tools/voice.py voice.zip 2`.

You cannot hear any of it: the user decides which voice is good.

On-screen words can be in English or Devanagari letters. For other scripts, use English letters on screen.

## Limits
- Rendering runs at about 1 frame a second on 2 cores. If commands have a time limit, run `npm run video` in the background or again: finished ranges are kept. Editing the story clears them.
- You cannot hear the result. Ask the user to check the voice and the music balance.

## Rules
- Original characters only. Do not copy a known character, show or channel.
- For children: gentle stories that are easy to follow, nothing frightening, and no pressure to buy or subscribe.
- Give each video its own story instead of repeating a template.
