# 3D Story Kit

Make 3D cartoon videos by telling Claude your story. The pictures are drawn with code, so there are no video credits to buy and no graphics card is needed.

![Demo](docs/demo.jpg)

You get a moonlit forest, soft lighting, characters that blink and talk, words on screen, original music and sound effects. It makes vertical Shorts and Reels (1080×1920) or widescreen episodes (1920×1080).

## Use it with Claude

**In the Claude app:** download this repo as a ZIP (Code → Download ZIP), attach it to a new chat and write:

> Unzip this and read CLAUDE.md. Make a 20-second vertical video: a shy cloud is scared of thunder. Show me the picture sheet before you render.

Claude needs code execution turned on.

**In Claude Code:** clone the repo, open it and ask for your story. Claude reads `CLAUDE.md` by itself.

## Use it by hand

You need Node 20+, Python 3 with numpy and scipy, and ffmpeg.

```bash
npm install
npx playwright install chromium
npm run sheet     # one picture every second: out/sheet.jpg
npm run video     # the finished video: out/video.mp4
```

Change the story in `src/story.js`, the characters in `src/actors.js`, and the size, length and sounds in `project.json`.

## Add a voice

Record yourself or use any voice tool you have the rights to, then run:

```bash
python3 tools/voice.py narration.mp3
```

It prints when each phrase starts, and mouths move with the voice in the next render.

## What to expect

- **It is slow.** On a 2-core machine it draws about 1 to 2 frames a second, so a 20-second video takes about 5 to 10 minutes. A stopped render carries on where it left off.
- **It is free of video credits, but Claude still uses your plan's limits** to write the story code. Rendering itself uses almost none.
- **The look is clean 3D cartoon,** not film quality.

## Please make it your own

Pebble, the demo character, is only a placeholder. Design your own characters and write your own stories. Videos that look mass-produced can lose monetisation on YouTube. If you make videos for children, mark them as made for kids and answer YouTube's AI questions honestly.

## Licence

The code is under the [MIT licence](LICENSE): use it for anything, including paid work. The Lilita One font is installed from npm under the SIL Open Font License.
