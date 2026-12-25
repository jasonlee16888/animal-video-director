# A1 · Model generation, credits and recovery

## Single test shot

For a low-cost first test use [the 16:9 opening frame](../examples/a1/flow-seat-first.jpg) from the local movie and `new PROJECT --template flow-test --mode preview --sound silent`. Run plan and use PROJECT/prompts/C01.txt. Select first-frame video, one output and eight seconds in an available compatible model. Check the live quote and permission before submitting. Keep the visual test silent. Never supply voice profiles, private files or an unrelated clip as a workaround. After ingest, preview S01:S04 and look for grounded feet before ear rebound and an actual change in the line of sight. The separate portrait cinema plan uses different staging, cut points and source IDs.

## Production plan

Treat every generated clip as a candidate with an independent length and price. A finished film can reuse a candidate multiple times. Validate actual access, allowed aspect, maximum duration, reference semantics and cost on the chosen service before submission. Use the official [Flow product](https://labs.google/fx/tools/flow), [model guide](https://support.google.com/flow/answer/16352836) and [credit table](https://support.google.com/flow/answer/16526234). Account and product availability can change. No subscription implies permission to spend. Do not hardcode quotas.

1. Run plan. Present the recommended test take, number of generations, quote, maximum exposure and retry policy. In the 32 s cinema board C02 is a candidate for an 8 s generation, edited to 6 s. Five accepted candidates would cover 40 source seconds. If the selected model cannot satisfy the request, change the shot design before quoting again.
2. Unless the user wants planning only, check for an authorized video integration. For web production use the supported browser interface. Follow its sign-in and handoff rules. No private APIs, saved login data, scraping or session export. If the user defers login, give the standalone prompts and an import path. Do not attempt login.
3. For each new clip use a fresh candidate ID and one output. Lock reference identity, size, aspect, visibility, opening and final pose, duration, exclusion of embedded sound, camera and lighting. Use a previous approved end frame only for action continuity. Confirm upload permission for each private source. If the output settings are ambiguous, resolve them or pause that action.
4. The CLI records authorization and state, not the submission itself. Commands below illustrate a hypothetical 12-credit quote and already approved 60-credit cap. Always substitute the actual values. Never interpret these example numbers as permission.

~~~sh
python3 "$AV/scripts/avd.py" status "$P"
python3 "$AV/scripts/avd.py" budget "$P" 60
python3 "$AV/scripts/avd.py" hold "$P" j01 C02 12 --model "selected-model"
~~~

After the hold, submit exactly once through the authorized interface. Record the returned job label without secrets. Download the actual MP4, reconcile any expense and ingest it. For an interrupted transfer retrieve the same output, avoiding a fresh generation.

~~~sh
python3 "$AV/scripts/avd.py" job "$P" j01 submitted "task label in project"
python3 "$AV/scripts/avd.py" ingest "$P" C02 /absolute/path/to/clip.mp4 --job j01
python3 "$AV/scripts/avd.py" cut "$P" test01 --preview S03:S04 --mute
~~~

Use the mute flag only for a silent test. Add sound before a requested sound preview. Track held, submitted and uncertain jobs against the cap. Resolve uncertainty by checking project history and the credit balance. Mark a non-billed attempt void only with evidence, billed attempts spent even when rejected. An imported job becomes spent. Correct a changed charge in the ledger with explicit evidence before continuing. Keep submission records private. The ledger lock is local. Avoid concurrent editors. If interrupted, ensure no writer is active and compare the ledger with real task history before removing a stale lock.

For a retake use a new job ID within budget and --retake on hold, then --replace on ingest. Reconfirm on any change to spending scope, external sharing or material account limits. Preserve the previous file for rollback. Copy the project folder when changing machines. Do not store cookies, tokens, private signed URLs or credentials in it.
