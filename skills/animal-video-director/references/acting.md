# Cut to what the animal did

The director watches the video. The local tools bind observations to the actual take, remap cues and render the selected frames. Keep prompts for already imported takes unchanged. Edit the shots, dialogue, notification track and mix.

## Choose an actual performance

1. During writing, give variable reactions a sync point. Write alternatives only for real differences in performance, never change a quotation, a factual claim or locked dialogue. Give fixed lines only a sync point. For shots with no planned alternative, rewrite unlocked dialogue after watching when needed.
2. Watch the source and inspect [contact and continuity](dailies.md). Record every relevant event in **source seconds** in one flow-watch call. The default time is the turning point. Named events can cue other lines. A new observation replaces the previous event list for that take. In preview mode follow processes only cues tied to the pilot take. For a new shot confirm the times afresh.
3. Run follow, compare proposals to the brief, then apply them before recording. The emitted time is shot start plus observed source time minus trim in plus signed offset. An early or late action changes the start while preserving the planned line length. Redraft collisions or an event outside the trim. When returning to an existing mix, preserve the previous version and plan a new track alignment. Never push stale recordings under a new line.
4. Re-run plan, listen to the new lines, align foley and inspect notification timing, then conform and render. Follow does not move previously recorded audio. For a fixed frame, speaker, line or time, omit any automation that could change it.

Example caption, keyed to a particular shot within a take

~~~json
{"start":22.55,"end":23.94,"speaker":"R","text":"好的，老板。",
 "sync":{"shot":"S03","offset":-0.10},
 "variants":{"nod":{"text":"收到，老板。","accent":"收到","direction":"轻叹"},
             "grin":{"text":"好的，老板。","accent":"好的","direction":"听得出满脸堆笑"}}}
~~~

For a secondary action add `"event":"jolt"` inside sync and provide `--event jolt=2.00`. No recognized action means author a new matching option or remove the irrelevant alternatives and write the observed line yourself. The following example times refer to the **original** hamster footage. Never log them as observations of another generation.

~~~sh
avd flow-watch "$P" C03 keep --at 6.65 --beat grin --event jolt=2.00 --note "抬眼后攥拳，停顿，再突然露出门牙。"
avd follow "$P"
avd follow "$P" --apply
~~~

## Hide a brief contact error using moving frames

If a genuine close-up can carry the beat, use an insert over the affected interval of the shot. Check the face, eyeline and continuity into and out of the edit. Use a new angle or redraw if the detail is missing. Avoid zooming a still. For a cast or style failure that survives the cut mark revise.

For the running take at 24 fps, use the following **only after inspecting that source**. Add this field to S02. The first cut lasts 28 frames, then returns to the whole animal. The second cut ends the shot.

~~~json
{"inserts":[
 {"frames":[30,58],"zoom":1.736,"from":[0.68,0.33],"via":[1,0.23],"to":[0.68,0.33]},
 {"frames":[162,192],"zoom":1.4285,"from":[0.65,0.40]}
]}
~~~

Use ordered half-open intervals of zero-based **shot-local output frames**. Use zoom above 1 up to 2. Position is the fraction of spare room from the left and top. Optional via is the midpoint. Omit to for a return to the starting framing. Each source frame stays on its own time. Do not also set punch. A marked issue in an adapt review must be trimmed out, covered by an insert, or replaced by a separately reviewed picture. Coverage checks time only. Inspect the rendered result in motion and record the verdict. Recheck the previous and next frames at every join.

## Keep the message separate from dialogue

For a portrait story, put short, original in-world messages in film.json under notices. Do not ask the video model to typeset them. Keep them away from eyes and top captions. Remove notices for a completely text-free version. Omit text for an online alert. Give any second line a separate reveal time. All times here are **film seconds**.

~~~json
{"notices":[{"start":17.27,"end":21.72,"sender":"老板","clock":"18:00",
             "text":"刚才文件发错了。","reply":"再跑一遍。","reply_at":19.06}]}
~~~

Each 9:16 notice needs at least 0.6 s, a sender of up to six characters and a 24-hour clock. Keep each message within 11 characters. Use avatar initial or bear. Leave at least 0.35 s before a reply and 0.5 s after. The editor clips the ASS layer for previews. It is already in clean.mp4 and captioned.mp4. To change it edit film.json and render from the raw takes. Never burn it twice.
