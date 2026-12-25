# Direct the voice · 配音

## Decide who is speaking

For an ordinary animal short, give the point-of-view character a brief inner voice. Use the audience's language. Keep one beat quiet before a reveal. Read the line aloud against the action. A thought can play over a closed mouth. For actual on-screen dialogue direct mouth shapes and reactions against the final recording. Never describe an inner monologue as lip sync.

Use narration for explainers, separate dry recordings per character for conversations, and no speech for an expressly wordless film. "Silent" means no audio. "No captions" controls only the text. Respect specific directions about language, voice, music, level and cost.

## Record before locking the edit

1. Draft `film.json` captions. For a spoken cue, optional `speaker` and `direction` describe the role and emotion. Never put stage directions in the visible text. Run `avd.py plan` to derive `voice-plan.json`. This draft is regenerated from the captions. Split out translated subtitles and non-spoken labels before sending a script to a voice tool.
2. Use the authorized existing voice for a continuing character. For new speech use Sound, follow its voice selection and approval requirements and render one dry track per speaker. Save required private source assets outside the publishable episode. Keep private voice IDs, continuation files, personal references and credentials out of public projects. An authorized local recording also works.
3. Listen to each line against the intended words, language, emotion and pronunciation. Remove stray instructions, long handles and clicks on an editing copy. If a line runs long, shorten the writing with approval when required or change the edit. Keep breathing and natural speed. Check the actual final waveform and listen again before setting cue endpoints. Do not invent a transcript from timing alone.
4. Mix approved speech with room, score and effects. Align each sound to a physical contact. Avoid competing words at a gag. Start from a dry voice around −17 LUFS integrated and adjust by ear. The mixer uses sidechain compression on the other tracks when speech is present. Compare the whole scene at normal speed and quiet phone volume. Do not certify speech from a level reading alone.
5. For an unavailable, blocked or failed voice track, stop that generation and follow the service rules. Retain the unaffected cut. Clearly label any subtitle-only output and never use a different service to bypass a refusal.

## Reproducible commands

Run from the repository root with `AV="$PWD/skills/animal-video-director"`. Each target must be a new directory. The tools accept local media, never log in and do not generate voices.

~~~bash
# A1 and B2 only. Keep the existing picture and mix a completed Mandarin performance.
python3 "$AV/scripts/dub.py" media/b2-zh.mp4 ../hamster-zh --example B2

# Supply your own edited dry audio, offset in seconds. A silent video is also accepted.
python3 "$AV/scripts/dub.py" ../unvoiced.mp4 ../own-mix --voice ../speech.wav --at 0.35 --bed-db -2

# One trimmed recording per SRT entry, in order, named 001.wav, 002.wav, ...
python3 "$AV/scripts/dub.py" ../unlettered.mp4 ../timed --lines ../lines --srt ../planned.srt
python3 "$AV/scripts/captions.py" ../timed/dubbed.mp4 ../finished --style B2 --srt ../timed/captions.srt
~~~

Use H.264 MP4 at time zero with a single picture stream. The output `dubbed.mp4` copies the picture stream and mixes the first existing audio stream with the new recording. Start from a speech-free source. `--replace-audio` drops the entire original sound, including effects. `--lines` uses the supplied start times, measures recording lengths and writes revised cue ends to `captions.srt`. Trim silence on working copies first. Overlapping lines are rejected. If speakers overlap intentionally, use the project mixer.

For new episodes add each authorized recording to `film.json` tracks with `role: voice` as shown below, set sound to mix, update captions against the final edit and run `avd.py cut PROJECT VERSION --require-voice`. This rejects a missing, muted or nearly silent voice track in the selected interval. The check cannot identify speech or verify words. For deliberate speech-free scenes omit that flag.

~~~json
{"file":"audio/lead.wav","role":"voice","at":0.4,"seconds":1.7,"db":0}
~~~

`demo.py` defaults to Mandarin voice on A1 and B2 when the subtitle language is Chinese. Use `--voice none` for no speech, `--lang none --voice zh` for Mandarin without captions, or `--lang en --voice zh` for Mandarin with English captions. The B4 sample has no recorded human speech. Other episodes require original performances timed to those episodes.
