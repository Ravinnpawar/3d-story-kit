# 3D Story Kit

Make 3D cartoon videos by telling Claude your story. The pictures are drawn with code, so there are no video credits to buy and no graphics card is needed.

![Demo](docs/demo.jpg)

You get a moonlit forest, soft lighting, characters that blink and talk with free voices, words on screen, original music and sound effects. It makes vertical Shorts and Reels (1080×1920) or widescreen episodes (1920×1080).

## Add it to Claude

**Claude on the web or desktop**
1. Open [claude.ai/plugins](https://claude.ai/plugins), click **Add**, then **Add marketplace**.
2. Paste `https://github.com/Ravinnpawar/3d-story-kit` and add **3d-story-kit**.
3. In a new chat, ask for your video:

> Make a 20-second vertical 3D video: a shy cloud is scared of thunder. Show me the picture sheet before you render.

**Claude Code**

```bash
claude plugin marketplace add Ravinnpawar/3d-story-kit
claude plugin install 3d-story-kit@ravinnpawar-kits
```

**No "Add marketplace" button?** Click **Code → Download ZIP** on this page, attach the ZIP to a chat and write: "Unzip this, read CLAUDE.md and make my video."

Claude needs code execution turned on. In a company account, an admin may need to allow plugins.

## Use it by hand

You need Node 20+, Python 3 with numpy and scipy, and ffmpeg.

```bash
cd skills/3d-story-kit/kit
npm install
npx playwright install chromium
npm run sheet     # one picture every second: out/sheet.jpg
npm run video     # the finished video: out/video.mp4
```

Change the story in `src/story.js`, the characters in `src/actors.js`, and the size, length and sounds in `project.json`.

## Give it a voice, free

Write who says what in `script.txt`, then run `npm run speak`:

```
narrator = bm_george
pebble = am_puck

narrator: Somebody ate the cake.
pebble: It was not me!
```

Each character gets its own voice, and mouths move in time. The voices come from [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), an open model under the Apache 2.0 licence. It runs on your own machine, with no account, key or credits. The first run downloads about 120 MB. There are English, Hindi, Spanish, French, Italian and Portuguese voices: `python3 tools/speak.py --voices` lists them.

**Prefer a real voice?** Record yourself, or use any voice tool you have the rights to, and run `python3 tools/voice.py narration.mp3`.

## What to expect

- **It is slow.** On a 2-core machine it draws about 1 frame a second, so a 20-second video takes about 10 minutes. A stopped render carries on where it left off.
- **It is free of video credits, but Claude still uses your plan's limits** to write the story code. Rendering itself uses almost none.
- **The look is clean 3D cartoon,** not film quality.

## Please make it your own

Pebble, the demo character, is only a placeholder. Design your own characters and write your own stories. Videos that look mass-produced can lose monetisation on YouTube. If you make videos for children, mark them as made for kids and answer YouTube's AI questions honestly.

## Licence

The code is under the [MIT licence](LICENSE): use it for anything, including paid work. The Lilita One font is installed from npm under the SIL Open Font License.
