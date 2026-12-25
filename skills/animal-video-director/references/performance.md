# Edit to the performance that came back

## Watch, decide, then record

Inspect [the scan](dailies.md), then use [action timing and moving inserts](acting.md). Open the actual downloaded video at normal speed with and without sound. Inspect frame sequences around contacts, occlusions and the last reaction. Use video understanding if available. Check the prop and performer identities against the preceding shot. Record what happens and when, including deviations. Never infer success from a duration or a thumbnail.

- **keep** when the visible actions carry the intended meaning.
- **adapt** when the character makes a useful unexpected move. Preserve the brief, the user's words if locked, factual claims and continuity. Revise the local shot boundaries, before/action/after/check notes and cues. Keep the already submitted take prompt intact. Optional shot field `"punch":[1.22,0.4,0.5]` crops moving footage at a cut. Zoom is 1–2, then horizontal and vertical offsets as fractions of spare room. Keep contact and ears in frame.
- **revise** when the scene loses identity, weight, essential action or meaning. Try an earlier exit, another real angle, sound repair or a new local composite. Do not hide missing animation behind pan-and-zoom, text or a freeze. A new paid generation requires available scope.
- An optional `--picture` on flow-watch accepts a fully timed MP4 for that take at source dimensions and duration. Keep camera motion, light spill, material and foreground occlusion when replacing a screen or sign. Review the composite separately. It replaces only picture. The original download remains available for sound. Avoid applying the same crop twice. Omit this option for ordinary editing.

### Worked example · 《最佳观影位》

The 8 s test expected the white rabbit to stay on the box. The actual take cleared the sailboat at about 4.55 s. Keep that choice. Cut closer from frame 57 to 100 at 24 fps. Show relief first. Iris out the projected movie after the thanks, place 全剧终 inside the screen above the ears, and let both pairs of ears drop. Use this example only when those events are present.

| Time | Performance | Mandarin line |
|---|---|---|
| 0.12–1.62 | Hushed anticipation | 嘘，彩蛋来了 |
| 2.40–4.10 | Lean round the obstruction | 哎，哥们儿，往边上挪挪 |
| 4.68–5.43 | The view clears | 谢了啊 |
| 6.39–7.65 | Dry delivery after the screen changes | 谢早了 |

Leave air before the last line. Place the impact on foot contact, not the ear rebound. For other stories find their own causal turn and sound cue.

## Finish within the same production request

Use the [voice](voices.md), [caption](captions.md) and [audio alignment](conform.md) directions. After locking action, edit film.json and run plan. For sync cues run follow and apply the verified result before recording. Prepare [the cover and copy](publicity.md) before flow-finish. Use the authorized character voices through the host speech tool. Listen to actual lines. Produce the requested separate effects, ambience and original score using Sound, or use supplied recordings. Never upload a private voice to Flow. Keep the character line brief and leave reaction time. Honor an explicit silent or text-free brief.

~~~sh
avd flow-watch "$P" "$TAKE" adapt --at "$TURN_SECONDS" --note "$OBSERVATION"
avd plan "$P"
# After recording lines as 001.wav, 002.wav, ... and preparing synchronized beds
avd flow-finish "$P" v01 --speech "$P/lines" --foley "$P/impacts.wav" --score "$P/music.wav" --captioned
~~~

For a single aligned performance use --voice FILE in place of --speech. Use --native-db only for cleared and reviewed native sound. Never double it with the same foley. Use the [speech decision](voices.md) in sound-plan.json. A voiced plan requires audible speech. Use --wordless to omit separate voice tracks, or --compare to retain the voiced version and export a speech-free alternate with matching pictures. A silent film uses sound=silent with no stems. Use --captioned for spoken stories, --sidecars for external text only or an empty captions array without --captioned for no subtitles. The mix timeline covers the whole plan. For a partial preview of a longer project use timed pilot tracks or a separate pilot edit rather than requiring recordings of future scenes.

Run [final review](review.md) on real outputs. The default captioned delivery yields captioned.mp4, the clean film or preview, editable .srt and .ass, cover, contact frames, review and edit-kit.zip. The ZIP contains the clean video, matching sidecars and, with --compare, wordless.mp4. Give the user the captioned film first. Do not distribute logs, source takes, isolated speech, private identifiers or generation history automatically. Report actual charges and any pending jobs separately.
