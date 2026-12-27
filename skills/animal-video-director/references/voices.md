# Direct the voice · 配音

多人说话先按[角色试音和反应留白](beats.md)做一轮对听。斥候在马背上换气，将军先压着声音发令，追不上队伍时再喊一次，牧人等手落到狗头才开口。三句单独听都动听，接起来也要能分出谁是谁。用户指定的演员、音色和兼角安排优先。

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

A user's direction wins. Set `speech` or use new's `--speech-mode` with inner, dialogue, narration, mixed, wordless or auto. Silent sound disables all audio. Wordless keeps the room, foley and any chosen score. For ambient-only omit the score. Text-free still permits speech. An inner voice needs no mouth motion. Verify visible dialogue against the actual recording before describing lip sync.

Run plan. Read sound-plan.json for the decision and warnings. With neither a beat nor an override, the tool uses available speakers and existing lines or tracks. It cannot interpret video. For a pilot with no spoken cues prepare a real background bed. Never downgrade requested speech just because a recording is missing.

## Mixed speech and custom recordings

> 开头和结尾由旁白讲，声音温和一点。灰兔中间插一句，用我上传的录音。配中文字幕，保留影院的环境声。

Translate the request into one timeline. For `new` use `--speech-mode mixed`, or merge these fields into the episode's `film.json`. Use separate speaker labels for narrator and characters. Only visible actors need to appear in the shot's cast.

~~~json
{
  "speech": "mixed",
  "voice_cast": {"旁白": "温和，像在讲一件趣事", "GREY": "低声抱怨"},
  "captions": [
    {"start":0.2,"end":2.4,"speaker":"旁白","kind":"narration","text":"他特意买了正中间的票。"},
    {"start":2.5,"end":3.1,"spoken":false,"text":"开场了"},
    {"start":3.4,"end":5.4,"speaker":"GREY","kind":"dialogue","text":"我花钱来看耳朵的？","direction":"压低声音问前排"},
    {"start":5.8,"end":7.9,"speaker":"旁白","kind":"narration","text":"正好对着两只耳朵。","voice_note":"这一句忍住笑"}
  ]
}
~~~

Use both kinds in mixed mode. In auto mode, marking both kinds also selects mixed unless the project is silent or a wordless visual pilot. Keep lines in chronological order. Let one thought end before the next speaker starts. Use an aligned full stem with `--voice` for overlapping performances and time the captions separately.

Run `plan` and check `voice-plan.json`. A cue's `voice_note` overrides the speaker's `voice_cast` preference for that line. The host uses these public notes when casting and directing. The CLI never creates or clones a voice. Keep real voice IDs, private samples and provider data outside the project. Speech preferences and local recordings work in single-mode films too.

For a mix of your own lines and other approved recordings, write a private `voices.json` alongside the actual recordings. Here the user's line is the second **spoken** cue.

~~~json
{
  "speakers": {"旁白": ["开场.wav", "收尾.wav"]},
  "lines": {"002": "灰兔自录.m4a"}
}
~~~

Either section can stand alone. Keys in `lines` are the stems of the numbered WAVs in the voice plan. Non-spoken subtitles never take a number. Assign explicit lines first, then consume the remaining files per speaker in chronological order. For a role with one remaining line, a single filename also works. Use relative paths under the map directory. Missing, surplus or overlapping recordings stop alignment. Only supply authorized final performances. The local project stores copies of the recordings under hashed filenames, so share the finished export or edit kit, never the entire project.

~~~sh
python3 "$AV/scripts/avd.py" plan "$P"
python3 "$AV/scripts/avd.py" conform "$P" --voice-map "$PRIVATE/voices.json" --room "$PRIVATE/影院.wav"
python3 "$AV/scripts/avd.py" cut "$P" v01 --require-voice --burn
~~~

For a reviewed Flow project use `flow-finish "$P" v01 --voice-map "$PRIVATE/voices.json" --room "$PRIVATE/影院.wav" --captioned` in place of conform and cut. After any rewrite, run plan again, check the order and match recordings to the new lines. Replace only the changed file in the map and realign the full list. A supplied full-length, timed recording can use `--voice` directly.

## Cast by ear

Honor the user's casting, including an intentional shared voice. Otherwise reserve each approved voice for that particular character across episodes. A new fox can sound completely different from the fox in another film. Cast new roles together, including leads in separate sample films. Choose from the scene and the relationship, without assigning gender or pitch by species or art style.

For each role, name the listener and what just happened. A fox embarrassed by a fall could mutter “别拍了” on an exhale while avoiding the lens. A lookout who hears a twig snap might cut the same words short to listen. Give the actor that cue. Listen for a real reaction, especially if the line sounds like an announcer reading a caption.

Before saving a new voice, confirm permission for the count and explain private storage and any deletion limits. Keep unapproved roles open while working on the picture. Never borrow another character's profile to fill a gap. Use an authorized recording if supplied.

## Record before locking the edit

1. Draft `film.json` captions. For a spoken cue, optional `speaker` and `direction` describe the role and emotion. Never put stage directions in the visible text. Run `avd.py plan` to derive `voice-plan.json`. This draft is regenerated from spoken captions. Mark labels and unspoken thoughts with `"spoken":false` so they keep their subtitle timing without taking a recording number. For translated subtitles or several cues on a single breath, record the original performance together, align a full --voice stem, and time the translated or split text separately.
2. For new speech use Sound, follow its casting and approval requirements and render one dry track per speaker. Keep private voice IDs, continuation files, personal references and credentials outside the publishable episode.
3. Compare a difficult line with the audition at similar loudness. Check identity, language, words, pronunciation and emotion. Trim stray instructions, long handles and clicks on a copy. Repair clipped syllables, a mechanical restart at a comma or a rushed ending. Keep the breath and hesitation. A retort may take half a second. A reluctant admission may need several. Move the cut or shorten unlocked wording if needed. Never force every line into a two-second slot. Listen again before setting subtitle times.
4. Mix approved speech with room, score and effects. Align each sound to a physical contact. Avoid competing words at a gag. Start from a dry voice around −17 LUFS integrated and adjust by ear. The mixer uses sidechain compression on the other tracks when speech is present. Compare the whole scene at normal speed and quiet phone volume. Do not certify speech from a level reading alone.
5. For an unavailable, blocked or failed voice track, stop that generation and follow the service rules. Retain the unaffected cut. Clearly label any subtitle-only output and never use a different service to bypass a refusal.

For final review, play roles or sample films in shuffled order with the screen hidden. Can you tell who spoke from the voice and delivery alone? Compare resonance, pace, breaths and how each phrase ends. If the raw voices already blend together, revisit casting within authorization. If only the performances match, redirect the reaction. If the mix hides a difference you heard in the dry tracks, fix the mix. Play the revised exports together again and record what you heard in the listening review.

## Compare one edit with and without speech

Use clean, speech-free room, effects and score stems. Align them first, then add `--compare` to cut or flow-finish on a voiced mix. It writes wordless.mp4 beside the clean voiced version. It copies the same picture and uses the beds before speech ducking. It omits speech subtitles. Diegetic messages remain. Embedded speech in a room track cannot be separated by this switch.

~~~sh
python3 "$AV/scripts/avd.py" flow-finish "$P" v02 --voice "$P/lead.wav" --room "$P/rain.wav" --compare --captioned
python3 "$AV/scripts/avd.py" review "$P" v02 --wordless
~~~

Use a fresh version. Check the first syllable, whether the line adds information, the listener's reaction and the last half second of both cuts. Listen for missing ambience after a compressor releases. A quiet-ending warning asks for review and can be intentional. Keep the voiced, captioned version as the default for complete stories. Offer the speech-free alternate when useful. For a single background mix use --wordless. Remove subtitles separately if a clean-only result was requested.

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
