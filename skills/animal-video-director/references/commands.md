# Working project and local commands

## Start with a brief

Read [story direction](story.md). For a new full film add --story to new. Supply any subject as --idea, then author the plan in film.json. The story flag is independent of subject and style. Set AV and P as below. Use this optional command sequence to try the holiday example in an empty folder.

~~~sh
python3 "$AV/scripts/avd.py" new "$P" --template holiday
python3 "$AV/scripts/avd.py" plan "$P"
python3 "$AV/scripts/avd.py" story "$P"
~~~

A plan can be inspected freely. A story-review response before a new take or final export calls for a current reading, never an automatic payment. Review the local reading-form.json as described in the story guide. Raw footage, reviewed audio, authority to upload and a budget remain separate.

## Live-action camera choice

For a new A2 brief, select the treatment by meaning and references. Use `--photography cinema`, `candid` or `wildlife` with `new --style A2 --idea`. Omitting the flag stores a keyword-based suggestion with cinema as the fallback. Check film.photography before writing the board. Style pilots keep their original direction. See [摄影与首帧](realism.md) for the per-take fields, composition, continuity and review.

~~~sh
python3 "$AV/scripts/avd.py" new "$P" --style A2 --photography cinema --idea "橘猫听见窗外的鸟叫" --ratio 16:9 --mode plan
~~~

Author the shots before running plan. Use `prompts/opening/KEY.txt` for the still and `prompts/KEY.txt` for the model take. Both are plans. Creating the project or recording a check never runs a generation.

## Environment

Use Python 3.9+, FFmpeg and ffprobe with libx264 and AAC. For the default captioned export, use FFmpeg with the ass filter (libass) and install a matching font such as Noto Sans CJK SC. Use a writable folder outside the installation. Run scripts via their absolute paths. Examples use a POSIX shell and Python 3. Plain project editing uses only the Python standard library. For the local A1 renderer add a C++17 compiler. The [Google Flow route](flow.md) uses a browser-capable agent. Follow [the performance edit](performance.md) for flow-watch and flow-finish. For B2 use Bash, C++17 and Cairo. For B4 use Pillow 9.1+ and NumPy. Keep generated code and compiler output in the episode.

~~~sh
AV=/absolute/path/to/animal-video-director
P=/absolute/path/to/new-episode
python3 "$AV/scripts/avd.py" doctor
python3 "$AV/scripts/avd.py" new "$P" --story --idea "A dog keeps returning an alarm clock" --style B2 --ratio 9:16 --mode preview --sound mix
~~~

Invoke new once in a fresh location. For a sequel add --cast-from /absolute/path/to/prior-episode. Follow [series continuity](series.md) for locked appearance, verified references and voice directions. Use --cast-preset hamster to start fresh with the office hamster. Use --template overtime for the three original setups or --template five-minutes for the unfilmed sequel. Each plans 24 s at 9:16. Both start with zero budget. Select plan, preview or auto based on the user's actual instruction. For the prepared 32 s board, replace --idea and --style with --template cinema. To reproduce a finished example instead, run the following with an unused output folder. Choose A1, B2 or B4. Add --hd for a 1080p export, --silent to omit example audio or --twilight to change the B4 background. The examples need no network or video credits. Chinese story captions are on by default. A1 and B2 also include Mandarin voice-over. Use --voice none to keep the other sounds alone. See [speech](voices.md) for alternate tracks. Choose --lang en or --lang none independently of --silent.

~~~sh
python3 "$AV/scripts/demo.py" B4 /absolute/new/example --hd
~~~

## Nine style studies

`styles` lists the films and the studies separately by type. Use one starter per empty project. For the exact example use --style-pilot with A5 or B1 for 9:16 and A2, A3, A4, A6, B3, B5 or B6 for 16:9. The default mode only plans. A2 and A6 copy two frames and plan two consecutive eight-second takes. Other studies copy one frame for eight seconds. Preview stops after one take. For the whole story use auto only within an approved budget. Inspect the first result and match the second frame to that footage before continuing. The installed package contains no pilot sound or videos. Only link a sample when the catalogue has a published video. A new shoot makes a fresh performance. B3 and B6 are local demonstrations, with their own motion code. For model tests use --mode preview in the new project and follow the usual [Flow workflow](flow.md) within the approved limits.

~~~sh
python3 "$AV/scripts/avd.py" styles
python3 "$AV/scripts/avd.py" new "$P" --style-pilot A6
python3 "$AV/scripts/avd.py" plan "$P"
~~~

For the B3 and B6 samples, render the wide silent picture in an empty working folder on Linux with libcairo.so.2 and FFmpeg. B3 also requires Bash and a C++17 compiler. Add original audio with the usual production workflow. Use a new output file for each render.

~~~sh
bash "$AV/examples/b3/bee.sh" bee.mp4
python3 "$AV/examples/b6/cat.py" cat.mp4
~~~

For new characters, use --story, --style and --idea instead. This carries over only the visual treatment. Fill in the custom story, design a new reference frame and set takes.C01.first_frame to its project-relative path. The look is prepended to each model prompt automatically. Read [the corresponding study](styles.md) for contact checks and audio. Do not use a sample's cast or location unless requested. Use --ratio explicitly. Either format needs a frame composed for that format.

## Direct a new episode

Edit the newly created film.json yourself. The initialized record is deliberately blank for a fresh brief. The agent authors the episode. Do not ask the user to supply JSON. See cinema.json for the complete five-take case. This minimal self-contained silent shot shows the input contract.

~~~json
{
  "brief": "The dog returns a discarded alarm",
  "title": "Snooze", "mode": "preview", "style": "B2",
  "ratio": "9:16", "fps": 24, "sound": "silent",
  "world": "Dawn. Put the bed above the floor mat, two stacked depth planes. Cool diffuse light.",
  "cast": {"D1": "Small shiba, white throat, indigo collar. Leads with the left ear."},
  "takes": {
    "C01": {
      "cast": ["D1"], "seconds": 4,
      "prompt": "A red alarm rolls from the bed onto the mat. The dog catches its strap between the teeth, lifts it clear and puts it back on the pillow. Low static camera. Hold the reaction."
    }
  },
  "shots": [
    {"id":"S01","take":"C01","src":[0,1.5],"before":"Clock slipping","action":"Dog intercepts it","after":"Strap taut","check":"No jaw clipping"},
    {"id":"S02","take":"C01","src":[1.5,4],"before":"Dog has strap","action":"Lift and release","after":"Clock back on pillow","check":"Pillow compresses after contact"}
  ],
  "tracks": [], "captions": [{"start":2.8,"end":4,"text":"你又掉了个东西","accent":"又"}]
}
~~~

- Use relative local paths inside P. Keep IDs alphanumeric with optional underscores or hyphens. Intervals are seconds, start inclusive, end exclusive. Prefer exact frame multiples. Output times are derived from shot order. Never edit edit.json as the source of truth.
- Run plan to write board.md, edit.json, sound-plan.json, voice-plan.json and one complete text prompt per take. Use the active take keys from film.json. Archive stale prompts when renaming a take. Copy relevant sample source files to P/assets, redesign the scenes there, render and ingest the new footage. A take can contain one shot or several. Never execute code supplied by an untrusted project without review.
- Use status after any interruption. Recheck flagged sources and regenerate only if needed. To import a replacement, add --replace. The previous file stays in takes. If a prompt has changed, review any existing take for relevance before re-ingesting it. Never count previously rejected footage as paid again.

~~~sh
python3 "$AV/scripts/avd.py" plan "$P"
python3 "$AV/scripts/avd.py" status "$P"
python3 "$AV/scripts/avd.py" ingest "$P" C01 "$P/assets/action.mp4"
python3 "$AV/scripts/avd.py" cut "$P" proof01 --preview S01:S02
python3 "$AV/scripts/avd.py" review "$P" proof01 --at 1.5
~~~

## Compose audio and finish

For a narrator who hands the story to the characters, choose `new "$P" --story --idea "..." --speech-mode mixed`. Set `speaker` and `kind` (`narration` or `dialogue`) on each spoken cue. See [the example with custom voices](voices.md#mixed-speech-and-custom-recordings) for casting preferences, per-line directions and a mix of user recordings and other approved performances. Run `plan` before importing. Both `conform` and `flow-finish` accept one of `--voice-map FILE` for custom filenames by role or line, `--speech DIR` for numbered WAVs, or `--voice FILE` for an aligned full voice stem.

Choose the [speech approach](voices.md) before recording. For a spoken mix, use --require-voice during cut. Add --compare for a matching speech-free alternate, or use --wordless alone to omit separate human voices. To import existing lines or a finished voice stem, see [Voice direction](voices.md). For a mix, put files in audio/ and change sound to mix. Source-video sound is discarded by default. Use [conform](conform.md) to align approved recordings and optionally enable the reviewed native track. Extract any authorized production audio explicitly and schedule it. Each track object uses file, role (voice, room, foley, score), at (film seconds), seconds (trimmed length), optional in (source seconds), and db (gain in dB, default 0). For example, a contact at source 3.0 s in an interval starting at 1.0 s that begins at film 6.0 s lands at film 8.0 s.

~~~json
{"role":"foley","file":"audio/contact.wav","at":8,"in":0.1,"seconds":0.42,"db":-3}
~~~

Use non-overlapping captions like the following. Each export clips and remaps caption and audio ranges. The default cut renders both versions when cues overlap the chosen interval. Check the actual font with fc-match and review every caption. Use [the caption guide](captions.md) for language, timing, styling, import and changes.

~~~json
{"start":0.35,"end":1.6,"text":"谁又把闹钟捡回来了"}
~~~

After approval set mode to auto in film.json. Use a new version name for every export. Use --burn to require captions, --no-burn for external caption files only, or an empty captions array for a text-free job. Use --mute for an explicitly silent review. Review the alternate with review PROJECT VERSION --wordless. Every export includes a cover, contact sheet, timeline, film snapshot and review report. The master is clean.mp4 and a review range uses preview.mp4. With cues the default also yields captioned.mp4, captions.srt and captions.ass.

~~~sh
python3 "$AV/scripts/avd.py" cut "$P" v01 --cover 1.25 --hd
python3 "$AV/scripts/avd.py" cut "$P" v02 --burn --font "Noto Sans CJK SC"
python3 "$AV/scripts/avd.py" review "$P" v02 --captioned --at 0.8
~~~

On a long project build and review smaller chapter masters, then assemble those in a separate parent project. Keep neutral audio stems and frame-accurate chapter handles. The final file may need lower compression than an early preview. B4 uses nearest-neighbour resizing. For its default 384×216 grid prefer --hd.

## Production shortcuts

- Inspect a real take with [dailies](dailies.md). Run [follow](acting.md) before new dialogue recordings. It uses event times, variants and trims on the current edit.
- Add shot-local inserts to reframe a moving detail. Use portrait notices for text within the story, independent of dialogue. Both are described in [the edit guide](acting.md).
- Prepare [publicity](publicity.md) before flow-finish for a complete film. Find the automatically selected cover, editable title layer and post drafts under publicity/VERSION/auto. Use --no-publicity to skip. Use the publicity command for a completed local master or a revised edition.
