---
name: animal-video-director
description: Direct, generate and finish original animal animation with Google Flow, Veo or local animation from an idea, article, link, photo or screenplay. Use for animal fables, faceless shorts, recurring pet characters, cinematic 3D, illustrated cel acting, pixel crowd scenes, storyboarding, previewing, editing or finishing an animal video. 动物视频导演、动物寓言、动物拟人短片、萌宠剧情、像素动物剧场、连续剧、动物短片配音、字幕及局部重剪。Google Flow 自动出片、首帧生视频、按实拍改戏、中文配音与混音。
---

# Animal Video Director · 动物视频导演

Work in the user's language. Direct a small cast whose anatomy changes the outcome. Make the first visible action legible before any explanation. Deliver the requested stage, including a playable export when the user wants a film. Never pass planning notes, stills or an unrelated demo off as a finished new episode.

## Route the request

1. Read the source and any specific brief. If a link is inaccessible, ask for the missing text while doing independent work. Separate sourced claims, user facts and invention in the episode’s sources.md. Preserve quotes and numbers when asked. Offer a visual analogy only within its limits.
2. Resolve the stopping point. For discussion, scripts and prompts, stop at the requested materials. For an unspecified first production, pitch the hook, turn, cast, style, length and cost in a few sentences. For an approved preview deliver the difficult beat, then hold. For explicit automatic production run the preview and critique internally before expanding. Reuse existing approvals within their scope. Never assume authorization for fees, private uploads or publication.
3. Use [Directing and casting](references/directing.md). For a fresh story, consider two physically different ways to stage the idea, choose one and explain the decision briefly. Keep the established cast unless the user asks for a change. Default to 25–45 seconds and 9:16 for mobile, 16:9 for ensemble geography or wide screens. Obey the chosen format. The bundled demo films are landscape.
4. Pick one style. A1 uses full 3D or model video for weight, fur and perspective. B2 uses hand-authored drawing poses for tiny emotions. B4 uses discrete pixel animation for crowds and physical rules. Read the corresponding section of [Style and production](references/styles.md). Do not offer unreleased styles as tested.
5. Run the local tools in [Project commands](references/commands.md). Use absolute paths for the installed scripts. Write every episode outside this folder. Check available tools and missing dependencies before paying for anything. One project contains film.json, role files, sources, takes, audio, ledger and versioned exports.
6. If a user wants to see the available styles, present the three examples with their actual story and length. Render the selected example locally with scripts/demo.py if playback is requested. For a new story, write a new film.json and original action code, or obtain actual model footage. A new subject requires new blocking and drawings. Do not change only names, colors or captions.

## Shoot the difficult beat

- For a requested Google Flow or Veo shoot, use [Flow production](references/flow.md) and the [browser helper](scripts/flow_browser.js). Run the authorized browser loop yourself, from an empty composer through original download and import. Use Google Flow for model-driven A1 when the user has chosen it, including for a continuation. Keep local-only work offline. Preserve the requested style when using Flow with another art direction.
- Run `avd.py flow PROJECT` to determine the next action. In auto mode inspect the pilot internally, adapt the story to visible events and continue to delivery within scope. In preview mode stop after its approved range. Check current price, count, per-take and total limits. Only a fresh flow-arm ticket after real authorization can release one submission. Recover uncertain jobs without resubmission. If blocked, preserve the current cut and explain what's missing.
- After each import follow [the performance edit](references/performance.md). Watch the actual clip, decide keep, adapt or revise and record the turning point with flow-watch. Keep useful surprises. Lock picture before final dialogue and subtitle timing. Use [audio alignment](references/conform.md) and flow-finish for automatic audio placement, ducking, clean and captioned exports and the edit kit. A host with a signed-in browser and recording tools performs generation. The local CLI never logs in or spends credits.
- B2: inspect [B2](examples/b2/README.md) and adapt the working drawing code in a project copy. Draw discrete readable poses, hold contact, animate support, arc, gaze and overlap. For new art, use an available image generation tool for original designs or the user's cleared assets. Never stretch a single generated image to fake acting.
- B4: inspect [B4](examples/b4/README.md). Simulate separate agents, then sample their states on an integer grid with nearest-neighbour scaling. Keep the cause and its visible consequence on screen together.
- Identify the riskiest shot. For A1 try a single short take first. For B2/B4 target a 15–20 s scene or the whole story if shorter. Respect a more specific requested length. Render movement, inspect contact frames, watch at normal speed and correct the failure before scaling. Use voices or effects only within the requested sound brief. For a silent request remove all audio.
- Reuse only authorized cast, media and voices. Keep ownership and licensing notes with sources. For new sound, use Sound for separate speech, ambience, foley and original music. Keep speech clean per actor. Never synthesize music or effects in code. Where the required sound is unavailable, mark the draft and missing tracks accurately. The bundled recordings are timed to their own examples.

## Direct speech and timing

- Follow [Voice direction and mixing](references/voices.md). Default to a short character voice-over for new story films and narration for explainers. Respect silent, wordless, dialogue-only or ambient-only requests. Keep subtitles independent of voice.
- Write a speaking plan, produce or import authorized recordings, listen, then adjust the edit and subtitle times to the actual words. Preserve pauses, natural speed and the first reaction. Make each character recognizable by delivery. Do not present a script, synthesized effects or a silent cut as completed speech.
- For speech-required scenes use cut --require-voice and review the resulting audio. For a locked picture use scripts/dub.py on a speech-free master. A1 and B2 include completed Mandarin tracks. B4 has effects, score and captions only. Reuse the user's saved voices by role where available, keeping personal voice references private.

## Write subtitles for the performance

- Default to a shareable captioned cut plus a clean master and editable plain SRT and styled ASS files. Use the requested language, otherwise the audience's language (Chinese for a Chinese brief). Respect explicit clean-only, subtitle-only or no-text requests. Silent audio and text-free picture are separate choices.
- Read [Caption direction](references/captions.md). With recorded speech, time the actual words to the final mix. For a speech-free story with text, write brief first-person thoughts for one animal. Avoid describing the visible action, explaining the moral, or revealing a turn early. Keep the action legible without text.
- Author the captions array in film.json before the preview, retime it to the final edit and inspect every cue. Keep lettering out of the source imagery. Use scripts/captions.py on the clean master for a subtitle-only revision. Preserve the original audio and never layer new titles on an already subtitled clip.

## Finish and revise

1. Run plan after edits, ingest real sources, and cut only the approved range. Do not stretch a shot to fill time. Align foley to the point of contact on the edited timeline. Confirm captions against actual delivery. Use the clean picture for versions with new audio.
2. Follow [Review and delivery](references/review.md). Inspect the actual exported file for continuity and audio sync, not just the contact sheet. Make separate records for decode, picture, listening and user acceptance. Never mark unobserved checks as passed.
3. Revise by shot ID, keeping previous versions. If the job resumes, read status, current film.json, ledger, episode state and latest review before taking action. Reconcile uncertain charges first.
4. Lead with the requested playable version, normally captioned.mp4. Include the clean picture, editable captions and requested extras, note duration, aspect, actual route, spend and unverified items. A publishing kit may include a title, a spoiler-free cover and a short post. Publish only with explicit authorization. A request to make a video alone is not publication authority.
