# Inspect each downloaded take

Run this after ingest. Source seconds start at zero for each take. The scan runs locally with FFmpeg and leaves the original, bill and edit intact.

~~~sh
avd dailies "$P" C02
avd dailies "$P" C02 --at 1.73
~~~

Watch the video through at normal speed. Read each sheet left to right, then downward. Use the matching JSON time arrays to go back to the source.

- **overview** samples up to 12 images. Track the animal's silhouette, face markings, accessories, prop ownership, screen direction and light against its cast card, first frame and story.
- **contact** shows nine successive decoded frames when available. By default the center is the largest mean frame change. Use `--at` for landings, foot plants, grasps, fast overlaps, changes of expression and each suspected fault. Look one beat either side. Check the supporting paw, surface, weight transfer and occlusion together.
- **continuity** puts the previous available take above the current one. Each row spans the source. Compare the actual cut edges at the chosen edit points too. Use `--against C01` to compare a different shot. If a previous take has a registered replacement, the comparison uses it.
- **alerts** mark near-still spans of at least 0.55 s and candidate jumps with an FFmpeg scene-change score of at least 8. A held reaction or intentional cut can trigger an alert. Small local defects can be invisible to these filters. Always inspect the actual pixels. No alert confers a pass.

## Check what actually appeared

Watch once without sound or captions. Trace the subject and any effect from its source to the result. Compare what you can see with the intended action. Look for a literal reading of a metaphor or a technical term that changes the animal, prop or effect. For example, airborne sparks should separate into points of light, slow down and fade. A cluster of solid objects hanging in the air or a launch from the wrong source changes the story.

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
