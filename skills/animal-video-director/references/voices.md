# Direct the voice · 配音

## Decide who is speaking

Complete stories default to a performed voice, timed subtitles in the requested language, and room or action sounds. For Chinese briefs use Mandarin and Simplified Chinese by default. With story enabled, visual alone never cancels speech. Choose explicit wordless for a no-voice request. Bare pilots and older projects keep the automatic table below. Use subtitles=false for an unlettered story master while keeping the internal recording cues.

Watch the turn without audio. Decide what words add. A joke can need a lie, a rescue a shout, a reunion just two wet footsteps. Assign the scene's dominant `story_beat` in film.json, or pass `--story-beat` to new. Judge the actual performance again after ingest. Never classify by animal, style or duration alone.

| What the audience needs | story_beat | Auto choice | Direction |
|---|---|---|---|
| The picture gives the whole answer | visual | wordless | Let a paw splash, an umbrella tilt or a whale call land alone. |
| A thought contradicts the evidence | excuse | inner | Wait for the guilty look. Keep the doughnut between the teeth. |
| One voice aimed at a listener | call | dialogue | Brace, pull, then call out on the same breath. |
| Another character's answer changes the action | exchange | dialogue | Cast separately, then play the exchange together. |
| A fact outside the frame | explain | narration | Finish the sentence before the discovery. |

A user's direction wins. Set `speech` or use new's `--speech-mode` with inner, dialogue, narration, wordless or auto. Silent sound disables all audio. Wordless keeps the room, foley and any chosen score. For ambient-only omit the score. Text-free still permits speech. For a mixed scene choose the principal treatment, then set speaker, direction and spoken on each cue. An inner voice needs no mouth motion. Verify visible dialogue against the actual recording before describing lip sync.

Run plan. Read sound-plan.json for the decision and warnings. With neither a beat nor an override, the tool uses available speakers and existing lines or tracks. It cannot interpret video. For a pilot with no spoken cues prepare a real background bed. Never downgrade requested speech just because a recording is missing.

## Record before locking the edit

1. Draft `film.json` captions. For a spoken cue, optional `speaker` and `direction` describe the role and emotion. Never put stage directions in the visible text. Run `avd.py plan` to derive `voice-plan.json`. This draft is regenerated from spoken captions. Mark labels and unspoken thoughts with `"spoken":false` so they keep their subtitle timing without taking a recording number. For translated subtitles or several cues on a single breath, record the original performance together, align a full --voice stem, and time the translated or split text separately.
2. Use the authorized existing voice for a continuing character. For new speech use Sound, follow its voice selection and approval requirements and render one dry track per speaker. Save required private source assets outside the publishable episode. Keep private voice IDs, continuation files, personal references and credentials out of public projects. An authorized local recording also works.
3. Listen to each line against the intended words, language, emotion and pronunciation. Remove stray instructions, long handles and clicks on an editing copy. If a line runs long, shorten the writing with approval when required or change the edit. Keep breathing and natural speed. A clipped first syllable, an unnatural reset at a comma and a rushed last word need a new reading or a cut repair. A longer clip alone cannot fix the delivery. Check the actual final waveform and listen again before setting cue endpoints. Do not invent a transcript from timing alone.
4. Mix approved speech with room, score and effects. Align each sound to a physical contact. Avoid competing words at a gag. Start from a dry voice around −17 LUFS integrated and adjust by ear. The mixer uses sidechain compression on the other tracks when speech is present. Compare the whole scene at normal speed and quiet phone volume. Do not certify speech from a level reading alone.
5. For an unavailable, blocked or failed voice track, stop that generation and follow the service rules. Retain the unaffected cut. Clearly label any subtitle-only output and never use a different service to bypass a refusal.

## Compare one edit with and without speech

Use clean, speech-free room, effects and score stems. Align them first, then add `--compare` to cut or flow-finish on a voiced mix. It writes wordless.mp4 beside the clean voiced version. It copies the same picture and uses the beds before speech ducking. It omits speech subtitles. Diegetic messages remain. Embedded speech in a room track cannot be separated by this switch.

~~~sh
python3 "$AV/scripts/avd.py" flow-finish "$P" v02 --voice "$P/lead.wav" --room "$P/rain.wav" --compare --captioned
python3 "$AV/scripts/avd.py" review "$P" v02 --wordless
~~~

Use a fresh version. Check the first syllable, whether the line adds information, the listener's reaction and the last half second of both cuts. Listen for missing ambience after a compressor releases. A quiet-ending warning asks for review and can be intentional. When the moment reads better in silence between effects, prefer the speech-free cut unless speech was requested. For a single background mix use --wordless. Remove subtitles separately if a clean-only result was requested.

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
