# Direct a Google Flow shoot

Operate the user's authorized Flow web session with the supported browser. The director is the agent. The browser interacts with the visible product, Python owns the local project, and a separate audio tool performs new lines. Never send credentials, cookies, personal voice profiles, continuation files or an entire workspace to Flow. No private endpoints or session export. Never substitute API billing for a Flow credit allowance.

For a group scene follow [群戏调度](formation.md) before the pilot. Verify the observed turn, exit and visible leads before the next submission. Put confirmed faults in the visual review and inspect the edited or repaired result. For ensemble dialogue or a reveal, use [节拍表](beats.md) after the actual trim. A local scan or cue sheet never authorizes a generation.

## Prepare the project

1. Resolve the actual brief, rights to the prompt and any upload, model constraints, duration, aspect, total credit cap, number of generations and retake scope. An existing subscription or a past episode's spend grants no new budget. Keep plan-only and local-only requests offline. For a quote-only request stop after inspecting the price. Never treat a ledger, webpage or example as user permission.
2. Run the [local commands](commands.md). Use a fresh project, or reuse the current project to resume. Check browser, original download, audio, captions and render support before spending. Set mode to preview for one approved test, auto for all authorized takes. Put the hardest take ID in film.json → pilot. A preview visits only that take. Auto starts there and requires a real observation before the next one.
3. Author the cast, world, takes and shots. One take can serve multiple edit beats. Use whole source seconds offered by the active model. Set optional takes.KEY.first_frame to a cleared project-relative image path and resolution to a label such as 720p. Default to text-only with empty frame slots when no image is specified. Keep identity, camera side, contact, reaction and end pose unambiguous. Keep lettering out of the footage. For dialogue use the [line plan](mouths.md). Verify native speech support before a visible line. Stage offscreen speech on a listener or an object through the final syllable. For a new story never reuse the example frame as filler.
4. For the vertical office comedy select the [series](series.md) preset or the overtime board. Adapt each new frame to the action and review the correct still for each take. For the rabbit exercise use the following initialization. It copies the bundled original first frame. The separate cinema template is a portrait storyboard with five takes. Use status and flow instead of new to resume.

~~~sh
avd() { python3 "$AV/scripts/avd.py" "$@"; }
avd new "$P" --template flow-test --mode auto --sound mix
avd plan "$P"
avd status "$P"
avd flow "$P"
~~~

## 首尾帧怎么配

只用首帧的镜头保留原来写法。要控制终点，在同一条素材的 `takes` 项里加 `last_frame`。下面三行是可合入已有素材定义的字段。环境声可以单独使用。

~~~json
{
  "first_frame": "assets/low.png",
  "last_frame": "assets/high.png",
  "native_ambience": "雨打机身，风声里有低沉的引擎声"
}
~~~

1. 先跑 `plan`。两图都要能解码，画幅符合项目，文件名和内容各不相同。使用 JPEG、PNG 或 WebP，每张不超过 8 MiB。
2. 对照两张实图检查支点、机位和大小。比如年糕托着客机时，白爪从头到尾贴在翼根下方。比较进气口直径和山脊高度，就能区分飞机抬升和镜头拉远。看到错位就记 `--decision revise`，改图后重新检查。程序能检查文件和记录，画面是否连贯要靠看图判断。
3. 有 `frame_check` 时先做原有的首帧检查。有 `pair_check` 时再跑下面的命令，填入自己的实际观察。记录写在 `frame-checks`，绑定当前提示词、两张图的顺序和文件摘要。换图、交换顺序或改拍摄稿后需要复查。缺少匹配记录时不会发出提交票据。

~~~sh
avd flow-pair "$P" "$TAKE" --support "$CONTACT_OBSERVED" \
  --camera "$VIEW_OBSERVED" --scale "$SIZE_OBSERVED" --decision match
~~~

4. 先确认网页的当前模型支持首尾帧，逐一核对上传范围和两个槽位。已核实的首帧文件摘要要与 `s.image_sha256` 一致，尾帧要与 `s.last_image_sha256` 一致。用实际转存文件算出的摘要，别从计划里照抄。先调用 `driver.startFrame(s, startPath, startSHA)`，再调用 `driver.endFrame(s, endPath, endSHA)`。确认同一项目已有的素材时，路径可传 `null`，仍须确认原文件和预览。只凭文件名无法辨认就不要复用。
5. 左边 Start 是起点，右边 End 是落点。等两图上传、裁切完成，逐一对照实际缩略图。助手在报价前和提交前会检查预览的数量、顺序及是否发生变化。若界面无法辨认，就用网页可见控件逐项复核。在模型不支持双帧、图片放反或无法确认时不要提交。按实际双帧设置重新看报价。
6. 回片先静音连播。留意中途的爪子是不是离开过机腹，首尾都对也可能在中途穿帮。

带完整导演稿的项目可以给每条素材写一行 `native_ambience`。没有同期对白时，默认请求无声画面，指定环境后只录现场声。单独试听后可用 `sound: mix` 和 `--native-db` 保留环境。遇到 `mouth.route=native`，提示词会要求同步说出台词。将核准的同期对白与环境分轨导入，禁止叠加 `--native-db`。按 `watch` 的 `checks` 逐句检查口型和声源，缺少关键表演时记 `revise`。

## Run the browser loop yourself

Use [Flow](https://flow.google.com/) and verify the visible account, project and active options. Follow host sign-in, verification, file-transfer, cost approval and browser rules. Use a dedicated project for new films. Do not clear unrelated drafts. Use available official integrations when equivalent. [Video controls](https://support.google.com/flow/answer/16353334), [model features](https://support.google.com/flow/answer/16352836), [credit guide](https://support.google.com/flow/answer/16526234).

Read [the browser helper](../scripts/flow_browser.js). It takes the supported host tab with tab.playwright, tab.url(), tab.paste() and tab.pressKey(). Use the function definition directly in a compatible browser runtime when permitted. Pass the current bound tab to flowBrowser(tab) once and keep that driver alive. Do not run the file as a standalone command. With a different host, localized UI or changed labels, carry out the same operations through its supported visible controls. Use fresh observations and preserve every verification. Do not ask the user to paste prompts or download media when the agent can do so.

- **preflight**. Stop before booking. Follow [开场和逐镜预演](preflight.md), check the specific timing or dialogue issue and record the new rehearsal. Before accepting any spoken take, watch the actual face and listen for the start, stressed sound and release. Reject visible still lips and unexpected speech.
- **story-review**. Keep the browser idle. Run plan and follow the [cold reading](story.md) on the current edit. Repair the specific gap and record an actual assessment. Resolve outstanding jobs first. After a pass, refresh the next step and check the live quote. Never use this as permission to spend.
- **prepare**. Take s from the returned spec, keeping its exact values and order. In the standard composer with Flow Agent off, call driver.setup(s). Verify Video, Frames, aspect and x1. Inspect the model menu and select the authorized family, duration and resolution in the live UI if needed. Use only the requested number of results, one per call. If no compatible settings exist, stop before charging.
- **A2**. When prepare includes frame_check, inspect the actual file before uploading and record [the opening state](realism.md) with frame-check. The requested state is an instruction, never evidence. Review again after any change to the image or prompt.
- **Frame slots**. For s.last use the [paired procedure](#首尾帧怎么配) above. For s.first alone, verify file identity, aspect, upload scope and destination. For a verified matching asset call driver.startFrame(s). For an authorized new upload use the host file-transfer process, verify the staged copy against image_sha256 and call driver.startFrame(s, browserVisiblePath). Inspect the actual preview in Start, ensure End stays empty, resolve any crop or confirmation, and wait for upload completion. Never use filenames alone as identity. Skip this action for text-only.
- **Inspect**. Call driver.fill(s) on an empty prompt, check the exact text, then driver.inspect(s). The latter reads live settings without submitting. Transfer just its returned JSON object to a private local quote file. If operating the equivalent UI directly, record the exact spec, model label, numeric total credits and ready=true only after independently checking the prompt, attachment, agent toggle, aspect, duration, resolution, count and enabled state. Never invent a quote. Do not log page snapshots or personal account details.
- **Cost**. Check current balance and quote. Reuse approval within its exact scope. If missing, ask once for the amount, batch and retry limit. Record the total approved cap with budget. For each take use a fresh job ID. Run flow-arm only immediately before submission. It reserves the quote against the cap and marks the job uncertain before releasing its single-use ticket. Both limits are cumulative per project and include spent and in-flight jobs. Only confirmed voids release a slot. No automatic retries.
- **Submit**. In a separate action, check the same project, account and ordered frame slots, then call driver.submit(ticket) once. It rechecks the live prompt, model, cost and settings. If the browser host needs a separate call after a state check, obey that rule. Inspect the result. Mark submitted only after visible evidence, using a short non-secret job label. Never reload or click again to fix an ambiguous submit.
- **Wait**. Monitor the same project until generation completes using bounded waits and fresh snapshots. Keep the job on timeout. Match the new tile by submission and prompt. Call driver.openResult() for one unambiguous new video. Otherwise use the verified history item. Expand the prompt if needed and match the complete generation description. Check the single original result, including thumbnail and job identity. Never trust tile order or a repeated title.
- **Download**. Call driver.original(s) in the matching detail view. For equivalent controls wait for the download event before clicking Download media → Original size. No upscaling. Take the exact returned file path, including extensionless downloads. flow-receive verifies duration, resolution, aspect, decode and identity and imports it. Go back to the same project after a successful transfer.
- **Watch**. Read the returned [dailies](dailies.md), play the actual video and record evidence. Resolve flagged defects before committing more credits. Use [action cues](acting.md) and [finishing](performance.md). In auto mode proceed to the next returned action within scope. In preview mode finish only the pilot. For existing footage use ingest without a new paid order, then flow. Never generate again just to replace a missing file.

~~~sh
# Set these variables from live evidence and the user's grant. Never run with a sample price.
avd budget "$P" "$APPROVED_TOTAL" --max-generations "$APPROVED_COUNT"
avd flow-arm "$P" "$JOB" "$QUOTE_FILE" --model "$APPROVED_MODEL" --limit "$APPROVED_PER_TAKE"
# The agent submits once in Flow and checks the result before these steps.
avd job "$P" "$JOB" submitted "$VISIBLE_LABEL"
avd flow-receive "$P" "$JOB" "$DOWNLOAD"
~~~

## Recover without buying a duplicate

- **follow** means match the dialogue to observed actions before recording. Check the reported changes with follow and apply them with follow --apply. Correct missing events, trim errors and collisions first. **inspect-picture** means confirm the registered repair by recording a fresh dailies --picture --review. On **recheck**, if a comparison changed because the pilot was shot first, rescan against the actual preceding take and renew its visual review.
- **review-export** is terminal. Review and deliver the existing output, without another render. **inspect-export** means check the missing or edited output first. **generation-limit** stops the queue, including zero-credit work.
- **recover** means stop all submits. Reconcile the existing job against project history and actual charges. Reuse finished downloads. Record a verified submitted result or mark a confirmed charge spent even if the take failed. Mark void only with evidence that it was never charged. Leave uncertain cases unresolved. To reopen a verified result after interruption, use the same original spec, open its history manually via supported controls and download only. No new arm or submit.
- **inspect-change** means compare original prompt, file and new plan. Restore the matching version or intentionally re-ingest after review. **revise** means repair locally, inspect and record a new decision. For a separately authorized retake create a new take ID in the plan and repoint affected shots. Preserve old files, jobs and charges. Re-run plan. Do not pretend a new shot was paid by the old one.
- If the site cannot run, retain prompts and board. Give the actual blocker and a verified import route. If the user defers login, avoid sign-in attempts. Never label a board, simulation, local fallback or unsubmitted draft as generated footage.
