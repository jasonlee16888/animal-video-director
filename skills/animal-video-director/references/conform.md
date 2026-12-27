# Match audio to the edited picture

For short local effects aligned to a reviewed source event see [动作音效](action.md#effects). Keep --foley for an already aligned full-length stem.

Use a mix project after watching the actual action and setting shot trims. Listen to each take. Keep embedded sound only if it is cleared, useful, and free of unwanted speech and music. Omit `--native-db` on a fresh edit to discard it. For a silent project skip this stage.

Run `plan` after the last edit. For spoken caption cues, prepare one approved dry WAV per line in `voice-plan.json` order, starting at `001.wav`. Trim pre-roll and long tails on copies. Never put voice identifiers, continuation files or credentials in the episode.

~~~sh
python3 "$AV/scripts/avd.py" plan "$P"
python3 "$AV/scripts/avd.py" conform "$P" --speech "$P/lines" --native-db -6 \
  --score "$P/music.wav" --score-db -12
python3 "$AV/scripts/avd.py" cut "$P" mix01 --require-voice --burn
~~~

- `--speech DIR` keeps each planned cue start and measures the WAV to set the cue end. Resolve timing collisions by revising the line or cut. Never accelerate dialogue to fit. Recheck pronunciation and caption legibility after export.
- `--voice-map FILE` applies the same timing to [recordings grouped by speaker or line](voices.md#mixed-speech-and-custom-recordings). Supply one local file per spoken cue. Supported extensions include WAV, M4A, MP3, FLAC, AAC, OGG, Opus and AIFF.
- Use `--voice FILE` instead for a full-length, already aligned voice stem (50 ms tolerance). Time captions by listening. For a text-free cut set `subtitles` to false and retain recording cues. For a wordless scene omit voice options and set speech to wordless. A single wordless export can also use --wordless. Mark an unspoken subtitle with spoken=false. Only spoken cues consume WAV numbers. Use --compare on a voiced export to audition the background on its own.
- `--native-db N` takes the first audio stream from each ingested shot at the same source trim, in final shot order. Use only after ingesting all shots. Rerun after a recut. For selective restoration or shifted impacts, prepare an aligned `--foley FILE` or `--room FILE` instead. Avoid doubling the same sound.
- `--room`, `--foley`, and `--score` accept local stems starting at film zero. Short beds stop naturally, longer ones trim to the film. Prepare fades and a deliberate music ending before import. Score gain defaults to −12 dB. The export mixer ducks the beds under speech.
- Repeating a supplied option replaces only that managed group in `film.json`. Other groups and hand-placed tracks stay. To drop a group, remove its entries with the corresponding `avd_conform` value (voice, native, room, foley, score). Recheck picture, caption timing and mix whenever the edit changes. Keep all source media and internal records private.
