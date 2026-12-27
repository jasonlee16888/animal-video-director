# Inspect each downloaded take

Run this after ingest. Source seconds start at zero for each take. The scan runs locally with FFmpeg and leaves the original, bill and edit intact.

~~~sh
avd dailies "$P" C02
avd dailies "$P" C02 --at 1.73
avd dailies "$P" C02 --dense
~~~

Watch the video through at normal speed. Read each sheet left to right, then downward. Use the matching JSON time arrays to go back to the source.

- **overview** samples up to 12 images. Track the animal's silhouette, face markings, accessories, prop ownership, screen direction and light against its cast card, first frame and story.
- **contact** shows nine successive decoded frames when available. By default the center is the largest mean frame change. Use `--at` for landings, foot plants, grasps, fast overlaps, changes of expression and each suspected fault. Look one beat either side. Check the supporting paw, surface, weight transfer and occlusion together.
- **contact_strips** show neighbouring frames across the take, 20 per sheet. At most 240 frames are included by default. Short takes get every frame. Longer ones get twelve runs from the opening through the final frame. If `strip_coverage.all_frames` is false, use `--dense` to check every frame of a risky movement. Each page lists `frame_numbers` and matching source `times`. Use those lists if the installed FFmpeg cannot print frame labels. Empty cells at the end carry no frames.
- **continuity** puts the previous available take above the current one. Each row spans the source. Compare the actual cut edges at the chosen edit points too. Use `--against C01` to compare a different shot. If a previous take has a registered replacement, the comparison uses it.
- **alerts** mark near-still spans of at least 0.55 s and candidate jumps with an FFmpeg scene-change score of at least 8. A held reaction or intentional cut can trigger an alert. Small local defects can be invisible to these filters. Always inspect the actual pixels. No alert confers a pass.

## Check what actually appeared

Watch once without sound or captions. Trace the subject and any effect from its source to the result. Compare what you can see with the intended action. Look for a literal reading of a metaphor or a technical term that changes the animal, prop or effect. For example, airborne sparks should separate into points of light, slow down and fade. A cluster of solid objects hanging in the air or a launch from the wrong source changes the story.

For a catch, brace or lift, inspect the strips in order, including the quiet middle. Follow one visible landmark on the load and the same patch of the support. Trace the paw back through the wrist to the shoulder. Count limbs before, during and after any occlusion. Check that the support remains connected when the load settles, resists, moves and releases. A convincing start and finish can hide a second paw, a detached forearm or a few frames of unsupported motion. For a visual model, ask for the first suspect frame, last suspect frame, first clearly recovered frame and the visible evidence. Verify those frames against the video at source size. A hidden joint may be uncertain. Record that uncertainty rather than guessing.

Step through both edges of each defect with `--at`. Record the affected source interval under `issues` with the visible evidence and the planned fix. Use `style` for a wrong material or shape and `motion` for an early launch or impossible trajectory. Exclude the faulty frames from covers, gallery stills and previews. When using a repaired shot, verify the exact frame in the finished cut before selecting it.

## Record a visual judgment

Copy the returned `template` file outside the scan folder before filling it in. Keep its take, hash, picture flag and default comparison unchanged. Use a fresh default scan for the official record after an alternate comparison. Write separate observations for every field in the template. New [A2 takes](realism.md) add light, camera, response and inertia to anatomy, contact, motion, cast and style. With an A2 photography profile also record setting (location, working space and light continuity) and reaction (the visible cue, attention shift or a justified absence). Use the returned review_focus. Check timing at normal speed before stepping through the contact. Compare the intended shot in scan.json with visible results. Describe the actual subject in a cutaway and specify what is off screen. Name visible evidence and mark genuine limitations. Choose **keep** only when there are no unresolved issues, **adapt** for footage usable through editing, **revise** when a fault blocks the edit. Give each defect an inclusive start and exclusive end in source seconds. For example, merge these fields into the existing template for the running hamster only when observed.

~~~json
{
  "decision": "adapt",
  "notes": {
    "anatomy": "Two paws swing past the cardigan. Both hind feet remain visible at lift-off.",
    "contact": "The feet briefly land on the desk in front of the wheel.",
    "motion": "The wheel continues to rotate. The hamster returns inside the rim.",
    "cast": "Green glasses, cream cheeks and red bow match the preceding desk shot.",
    "style": "Left sunset light and knit texture carry across the cut."
  },
  "issues": [{"kind":"contact","src":[1.25,2.416667],"note":"Cut to the moving face during the missed foot plants."}]
}
~~~

~~~sh
avd dailies "$P" C02 --review "$P/notes-C02.json"
~~~

Issue kinds match the keys of notes in this template. Rescan if the take or preceding comparison changes. Continue the [performance edit](performance.md) and record the actual turn in `flow-watch`. For a registered replacement run `avd dailies "$P" C02 --picture --at 1.73` and inspect both ends of the repair. Record a separate `--picture --review FILE` if needed. Review the assembled film in motion, with sound, before delivery. Never send the local scan folder as public material.

## Find candidate trims after review

~~~sh
avd dailies "$P" C02 --usable
avd dailies "$P" C02 --usable --min-seconds 1.5 --min-frames 52 --edge-frames 6
avd dailies "$P" C02 --picture --usable
~~~

Run this separately after saving the visual review for that exact source and default comparison. A replacement picture needs its own review. The command checks the files and writes `usable.json` beside the review. It leaves the review, edit, ledger and sound unchanged. A `revise` decision stays in force. Even a full-length candidate needs a visual check. Scan alerts alone never remove a frame or establish a pass.

1. Read `excluded` and its zero-based `issue_indices` into `issues`. Each marked source interval expands outwards to exclude every overlapping decoded frame, then touching and overlapping exclusions merge. The tool uses presentation timestamps relative to the first frame. It accepts the six-decimal timestamps printed by the scan. The search ends at the last complete frame within the plan, original and selected picture.
2. Open the sheets listed under `boundaries`. Compare the final good frame with the first suspect frame, then the final suspect frame with the first recovered frame. `excluded_frames` lists the marked frames in that window. `--edge-frames` controls inspection on either side, from 1 to 24 frames, default 4. It adds no padding. If the fault lasts longer, correct the original observation, submit `--review` again and regenerate the report.
3. Read `candidates` in source order. Each `frames` pair starts at zero-based frame in and ends just before frame out. `frame_count`, source `src` in seconds and `seconds` describe the full remaining span. Both minimums apply when given. They filter spans without shortening or joining them. An empty list means no span meets the criteria. Select a continuous portion with enough room for the action. Use a candidate’s `src` values as [`edit_src`](action.md) within the shot’s original planned range. Preserve the shooting script. Check the actual export, especially when delivery fps differs from the source. [Insert frames](acting.md) use shot-local output numbering.
4. For a matching raw take, `markers` carries existing `flow-watch` observations inside that span. A null `event` denotes the observed turn. `at` and `frame` refer to the source. `offset` in seconds and `frame_offset` count from the candidate in. At normal speed, cue time equals edited shot start plus source event time minus the chosen trim in. Recalculate after further trims or speed changes. Observe replacement picture events afresh. Listen across both joins.

For example, on a 24 fps source, a recorded fault from 1.291667 to 3.166667 seconds removes frames 31 through 75. If the support is visibly restored at 76, a 52-frame cut can run from 76 up to, but excluding, 128. A visible impact at frame 88 falls 0.5 seconds after that cut starts. Establish each of these landmarks from the current footage.
