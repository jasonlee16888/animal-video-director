# Subtitles with a point of view · 动物短片字幕

## Choose one voice

For a spoken film, transcribe what the audience actually hears in the final cut. Match speaker changes, sentence breaks and pauses. Check names and numbers against the source. Mark inaudible words for review. Never label an invented line as a transcription. Ask for accessible audio or a transcript when necessary. No speech recognition engine is bundled.

For a wordless story leave self-explanatory gestures free of text. If story captions are requested, choose one point of view, write a short thought, and mark it with spoken=false. The shareable cut defaults to the brief's language. An explicit request for a text-free film takes priority. If the user wants accessibility captions, separately annotate meaningful non-speech sounds on the actual audio timeline. Keep this track distinct from invented thoughts.

| Example | Beat | Line | Timing choice |
|---|---|---|---|
| A1 | Grey rabbit watches the sail disappear | 我花钱来看耳朵的？ | Wait for the ears to spring up at 2.9 s. |
| B2 | The hamster cannot get in | 门怎么变窄了？ | The first impact gets a beat of its own. The door has stayed the same. |
| B4 | The back of the queue catches up | 可我还没学刹车！ | Cut to the yellow hat first. Clear the sky for the jump. |

## Place the type

1. Enter cues in the final edit's seconds. Use the start frame of the thought and clear it before the next reaction when possible. Aim for one natural phrase per cue and enough time to read it aloud. A good Chinese starting point is 5–12 characters and 1.3–2.5 seconds. Preserve deliberate silence. Do not reduce real speech to meet this heuristic.
2. Lower centre is the default. Change a whole beat to `top` if it masks feet, a prop or the landing. Keep vertical clips clear of bottom controls and right-hand buttons. One optional accent must occur verbatim in the text. Avoid rapid switching or flashing word-by-word effects.
3. Verify every cue at the delivery size. Scrub across changes, then play in real time. Look for clipped text, missing characters and the subtitle revealing a surprise before the image. If a line competes with the best pose, delay or remove it. For recorded speech, preserve sync and move the type instead.
4. Retain the unlettered master. A subtitle-only revision starts from that master, with the same time base. Never use an already burned copy as input.

## Save the edit

The agent writes `film.json` for new episodes. Each cue is one or two plain lines. Overlaps, negative times, missing emphasis words and embedded ASS markup fail validation. A preview trim clips the cue to the selected shot range and restarts its clock at zero. The shot plan includes cue times. An empty list is valid for a deliberately clean project.

~~~json
{
  "captions": [
    {"start": 0.38, "end": 2.13, "text": "家里没剩几颗了", "accent": "没剩几颗"},
    {"start": 2.28, "end": 4.17, "text": "就拿这一颗", "accent": "这一颗", "position": "bottom"}
  ]
}
~~~

For a subtitle-only revision use the external project paths from [commands](commands.md). Use a fresh output directory each time. FFmpeg needs libass, libx264 and a font covering the target language. Use an MP4 with a single normal video stream and optional AAC mix, starting at zero. Verify source timing before applying the supplied example tracks. Simple numbered UTF-8 SRT files provide text and timing. JSON also controls position and emphasis.

~~~sh
python3 "$AV/scripts/captions.py" "$P/exports/v01/clean.mp4" "$P/exports/words02" --style B2 --json "$P/film.json"
python3 "$AV/scripts/captions.py" "$P/exports/v01/clean.mp4" "$P/exports/words03" --style B2 --srt "$P/my-edit.srt" --font "Noto Sans CJK SC"
~~~

For the exact demo master, replace the last input option with `--example zh` or `--example en`. Example assets store the two languages together in `examples/<style>/captions.json`, alongside plain SRT files. These example timings apply only to their corresponding 10 s or 20 s film. The portrait cinema board has its own draft times. Retiming is required after any change to the edit.

Default deliverables are a playable burned MP4 plus the existing clean file, SRT and ASS. Plain SRT carries no styling. ASS preserves the colour and position choices. The stand-alone tool re-encodes the video for lettering and copies the first audio stream without remixing. Review the new export and keep the clean source. For a cut without libass, use `avd.py cut ... --no-burn`, deliver sidecars and identify the missing burn-in.

For mobile A1 shots use short lines. Set an optional cue field `"emphasis":"pop"` for a sudden reply or a beat in a count, `"emphasis":"fade"` for a quiet thought, or omit it for steady text. A scale between 0.8 and 1.3 is limited by available width. Inspect the result at phone size. Use [action cues](acting.md) for timing and story messages. Avoid top dialogue when a message is visible.
