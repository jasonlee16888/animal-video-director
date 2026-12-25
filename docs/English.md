<div align="center">

[简体中文](../README.md) · [English](English.md)

# Animal Video Director

**Give your idea a cast of animals.**

Choose a scene, look at the acting, then finish the film.

</div>

| A1 · Cinematic 3D | B2 · Illustrated animation | B4 · Pixel theatre |
|:---:|:---:|:---:|
| [![A rabbit jumps onto a crate at a screening](../media/a1.gif)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/a1.mp4) | [![A hamster stuffs one more acorn into its cheeks](../media/b2.gif)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b2.mp4) | [![A tiny penguin vaults over the queue](../media/b4.gif)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b4.mp4) |
| [The Best Seat · 10 s](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/a1.mp4) | [One More Acorn · 20 s](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b2.mp4) | [The First Penguin to Brake · 20 s](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b4.mp4) |

Each GIF comes from the film it links to. All three demos use original local animation, 24 fps, with separate audio tracks created with Sound. Click an image to watch with sound via jsDelivr, or [download the MP4 files directly from GitHub](../media/).

## Start with an idea

Install the entire [animal-video-director](../skills/animal-video-director) folder in a compatible agent's skills directory, or ask your agent to install it from this repository. A file workspace and command execution are needed to render.

> Use $animal-video-director to make a silent comedy about a hamster that cannot get through its own door. Draw the acting in B2. Let me see the first collision before making the rest.

For a new episode the agent writes the story, creates the shot plan and adapts the original action and artwork. The demo command reproduces the bundled films. The command line handles media, trims, review frames, captions, audio placement, credit records and versioned exports. It does not authenticate with a video provider.

## Render locally

Use Python 3.9+, FFmpeg with libx264 and AAC, and ffprobe. For A1 add a C++17 compiler. B2 needs Bash, C++17 and Cairo. B4 needs NumPy and Pillow 9.1+. Linux and WSL are convenient targets. Pick a fresh output directory for each run.

~~~bash
git clone --depth 1 https://github.com/jasonlee16888/animal-video-director.git
cd animal-video-director
AV="$PWD/skills/animal-video-director"
python3 "$AV/scripts/avd.py" doctor
python3 "$AV/scripts/demo.py" B4 ../penguins --hd
~~~

Open `../penguins/exports/v01/clean.mp4`. Choose A1 or B2 with a different output folder to try another film. [Project commands](../skills/animal-video-director/references/commands.md) cover authoring new projects, previews and final assembly.

The 32-second portrait [cinema board](../skills/animal-video-director/references/cinema.json) is a separate model-ready plan. A1's 10-second landscape film was rendered locally. Live Google Flow submission has not been tested for this release. The [production guide](../skills/animal-video-director/references/flow.md) covers approved tool use and manual import.

Thanks to [Stickman Video Director](https://github.com/doorlessai/stickman-video-director) for inspiring the dual production routes, the preview checkpoint and the gallery layout.
