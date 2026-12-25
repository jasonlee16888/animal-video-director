# Draft a cover and a post

Write the draft after locking the edit. A full flow-finish builds the auto edition before review. Inspect the actual finished cut and revise any spoilers. Default to a local draft for a full story. Skip previews, narrowly requested edits and requests without extras. Never upload, schedule or send these files without separate authorization.

1. Identify the first reveal in the **edited master**. Choose an exclusive cutoff before that instant. Leave room for the animal's eyes, the object and any message overlay. For a turn at 7.8 seconds, set `until` to 7.7. If the twist begins earlier, shorten the window.
2. Write `publicity.json` at the project root. Use the audience's language. Write the title like a specific situation, put a short two-line hook on the cover, and let the first line of the post stand alone as a short teaser. Use the actual performance. Remove account details, private prompts, spoilers and invented metrics. Omit hashtags with `tags: []`.
3. For an existing master or a revision run `avd.py publicity PROJECT VERSION`. Review both poster and post, including a phone-size view. The automatic pick ranks opening frames for contrast, exposure, change and available blur measurements. It cannot judge story meaning. If the winning frame shows a blink, bad anatomy or the joke too early, use a new edition and the reviewed time.
4. Deliver only the requested files. Keep the master, caption files and editing history intact.

Example for a character about to clock out

```json
{
  "title": "下班前一分钟，老板突然上线了",
  "headline": "下班前一分钟\n老板上线了",
  "post": "17:59，电脑都合上一半了。\n老板发来一句“帮我跑一下这份数据”。\n在仓鼠公司，这个“跑”字得当真。",
  "tags": ["打工日常", "仓鼠短剧"],
  "until": 7.7,
  "position": "bottom"
}
```

If the draft is missing, start from the archived title and first two caption cues before the cutoff, or the opening premise and duration. The fallback uses at most the first 40% or 8 seconds, whichever is shorter. Rewrite a working title or production notes before delivery. Use one or two short lines for `headline`, empty for an unlettered poster. Use `position` of `top` or `bottom`.

```sh
python3 "$AV/scripts/avd.py" publicity episode v2
python3 "$AV/scripts/avd.py" publicity episode v2 --edition second --at 6.625 --until 7.7
python3 "$AV/scripts/avd.py" publicity episode v2 --edition plain --plain
```

Find files in `PROJECT/publicity/VERSION/EDITION/` (default edition `post1`). Use `cover.jpg` and `short.txt` for a short feed post or `post.txt` for the full copy. `frame.jpg` is the actual master frame without extra lettering. Existing in-scene messages remain visible. `title.ass` is the editable type layer when enabled. Copy `copy.json` to the project as `publicity.json` to refine it. `report.json` records zero-based frame indices and the source checksum. Keep reports private. Choose a fresh edition for each revision.
