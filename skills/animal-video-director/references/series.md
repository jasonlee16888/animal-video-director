# Returning characters · 续集选角

Use the latest approved episode as the source. Keep an actor ID stable across films. Save only reusable appearance, a short list of visible landmarks, vocal delivery and a cleared still. Keep changes in knowledge, mood, possessions and the final pose in `cast/episode.md`. Read those separately and carry only what the new story needs. Keep private voice profiles and identifiers outside the episode.

## Start with the office hamster

~~~sh
avd() { python3 "$AV/scripts/avd.py" "$@"; }
avd new "$NEXT" --cast-preset hamster --idea "老板说就开五分钟" --mode plan
~~~

Role `R` has green glasses, a mint cardigan, a burgundy bow, golden fur and cream cheeks. Read the still named in `film.json → cast_lock → R → image`. Give her a new goal and a new scene. For example, the seed she leaves beside the laptop at the start of a short meeting has sprouted by the time it ends. Change the world, lighting and action to suit the new setup. Author the shots from scratch. No old script, voice recordings or generation budget comes with the role.

## Save a different recurring actor

~~~sh
avd cast-lock "$PREV" H1 --look "Young otter, dark wet fur, pale muzzle." \
  --anchors "white left eyebrow, red scarf knotted on the right" \
  --delivery "轻声快讲，句尾稍停" --image assets/otter.png
avd new "$NEXT" --cast-from "$PREV" --idea "水獭把自己的影子当成了邻居" --mode plan
~~~

- Use an existing cast ID. `--look` defaults to its description. Exclude shot staging or temporary costume damage. `--image` accepts a project-relative PNG, JPEG or WebP. Inspect the picture for unrelated subjects and private details before saving. FFmpeg decodes it to a metadata-free PNG. Omit it for a text-only card and disclose the missing visual reference.
- The default saves a card in `cast/series.json` for later episodes. Existing footage retains its original prompt. For a new unscheduled production, add `--activate` to apply the card now. Repeat for each returning actor. `--replace` deliberately replaces a complete card, so supply every field to retain.
- `--cast-from` imports cast, world, style, aspect and approved cards into a new project. Direct style and aspect choices override inherited values. Older films with no cards still transfer their cast text. Record any missing visual reference. Review inherited text and the new brief for conflicts before planning.

## Direct the next episode

1. Keep `cast` and `cast_lock` intact. For recovery, `cast/active.json` is the independent copy of `cast_lock`. Add new actors as needed. Put only performers visible in a take in its `cast`. Assign `speaker` on each spoken cue. Plan adds anchors to that actor's prompts and delivery guidance to the voice plan. Use the approved voice via the private role mapping if available.
2. Inspect each reference. In the available image tool, compose a fresh start frame where needed using cleared reference material. Compare anatomy, marking side and prop ownership before setting `takes.KEY.first_frame`. The CLI checks reference integrity locally. It never sends identity files to Flow automatically. Use only authorized uploads.
3. Run `plan`. A mismatch in appearance or a missing or changed reference stops the plan. Restore the approved copy, or explicitly save a redesigned role before shooting. Review the first clear pose, motion peak and final pose against the original. The checks protect the inputs. Only watching the footage establishes what the model actually drew.
