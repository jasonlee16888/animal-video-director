// Browser-host helper. Pass the supported tab handle. No network client or browser launch.
// Keep one driver instance per shoot. Each call is a separate observable action.
function flowBrowser(tab) {
  const pw = tab.playwright
  const button = name => pw.getByRole("button", {name, exact:true})
  const box = pw.getByRole("textbox", {name:"What do you want to create?", exact:true})
  const choose = name => pw.getByRole("radio", {name, exact:true})
  const read = node => node.innerText({timeoutMs:3000})
  const norm = s => s.replace(/\s+/g," ").trim()
  const check = (ok, message) => { if (!ok) throw Error(message) }
  const used = new Set()
  // Thumbnail identities stay in this tab only. Never copy their URLs into quotes or logs.
  let pair = null
  const ingredients = () => button("Image ingredient")
  const pairId = s => JSON.stringify([s.take,s.first,s.image_sha256,s.last,s.last_image_sha256])
  let prepared, project, checked, previous, inFlight=false

  async function scope(detail=false) {
    const url = await tab.url()
    const match = url.split(/[?#]/)[0].match(/^https:\/\/flow\.google\.com(\/(?:u\/\d+\/)?project\/[\w-]+)(\/edit\/[\w-]+)?\/?$/)
    check(match && !!match[2]===detail, "Check Flow project or result view")
    check(!project || project===match[1], "Project changed")
    return match[1]
  }
  async function composer() {
    await scope()
    check(await button("Flow Agent").getAttribute("aria-pressed")==="false","Use the standard composer")
    check(await box.isVisible(),"Missing standard composer")
  }
  async function setup(s) {
    check(!inFlight, "Resolve the current result first")
    project = await scope()
    prepared = undefined
    pair = null
    await composer()
    check(!norm(await read(box)) && !(await button("Clear prompt").isVisible()),"Protect existing draft")
    await button("Settings trigger").click()
    for (const option of ["Video","Frames",s.ratio,"x1"]) {
      const radio = choose(option)
      await radio.waitFor({state:"visible",timeoutMs:4000})
      if (await radio.getAttribute("aria-checked")!=="true") await radio.click({timeoutMs:3000})
    }
    await tab.pressKey(null,"Escape")
    return await read(button("Settings trigger"))
  }
  async function preview(index) {
    const image = ingredients().nth(index).getByRole("img",{name:"Ingredient image",exact:true})
    await image.waitFor({state:"visible",timeoutMs:5000})
    const src = await image.getAttribute("src")
    check(src, "Cannot identify both visible previews. Check the slots manually.")
    return src
  }
  async function checkPair(s, count) {
    check(pair && pair.id===pairId(s) && pair.images.length===count, "Recheck the approved frame pair")
    check(await ingredients().count()===count &&
      await button("Swap first and last frames").isVisible() &&
      !(await button("Start").isVisible()) && (await button("End").isVisible())===(count===1),
      "Check the two frame slots")
    for (let i=0; i<count; i++) {
      check(await preview(i)===pair.images[i], "Frame changed or Start and End were swapped")
    }
  }
  // For a pair, pass the digest of the verified staged file in this slot, not just its name.
  async function attach(s, slot, approvedUploadPath, verifiedSHA) {
    await composer()
    const end = slot==="End", name = end?s.last:s.first
    check(name && await button(slot).isVisible(),"Need an empty "+slot+" slot")
    if (s.last) {
      check(s.first && s.first!==s.last && s.image_sha256!==s.last_image_sha256 &&
            /^[a-f0-9]{64}$/.test(verifiedSHA) &&
            verifiedSHA===(end?s.last_image_sha256:s.image_sha256),"Verify the ordered frame hashes")
      if (end) await checkPair(s,1)
      else {
        check(await ingredients().count()===0 && await button("End").isVisible(),"Start with two empty slots")
        pair = {id:pairId(s), images:[]}
      }
    }
    const index = end?1:0
    await button(slot).click()
    await button("Upload media").waitFor({state:"visible",timeoutMs:5000})
    const option = pw.getByRole("option",{name,exact:true})
    if (approvedUploadPath) {
      check(approvedUploadPath.split(/[\\/]/).pop()===name && await option.count()===0,
            "Check filename or use the verified existing frame")
      const [chooser]=await Promise.all([pw.waitForEvent("filechooser",{timeoutMs:5000}),
                                         button("Upload media").click()])
      await chooser.setFiles([approvedUploadPath])
    }
    if (await ingredients().count()===index) {
      await option.waitFor({state:"visible",timeoutMs:20000})
      check(await option.count()===1,"Ambiguous "+slot+" frame")
      await option.click()
      await button("Add to prompt").click()
    }
    const chosen = s.last ? ingredients().nth(index) : ingredients()
    await chosen.waitFor({state:"visible",timeoutMs:5000})
    if (s.last) {
      const src = await preview(index)
      check(!pair.images.includes(src), "Duplicate Start and End previews")
      pair.images.push(src)
      await checkPair(s,index+1)
    }
  }
  async function startFrame(s, approvedUploadPath, verifiedSHA) {
    return attach(s,"Start",approvedUploadPath,verifiedSHA)
  }
  async function endFrame(s, approvedUploadPath, verifiedSHA) {
    return attach(s,"End",approvedUploadPath,verifiedSHA)
  }
  async function fill(s) {
    await composer()
    check(!norm(await read(box)), "Protect existing prompt")
    await box.click()
    await tab.paste(null,s.prompt)
    check(norm(await read(box))===s.prompt, "Prompt did not stick")
    return await pw.domSnapshot()
  }
  async function quote(s) {
    await composer()
    check(norm(await read(box))===s.prompt && s.outputs===1, "Check exact prompt and output count")
    if (s.last) await checkPair(s,2)
    else check(await button("End").isVisible() &&
          await button(s.first?"Image ingredient":"Start").isVisible() &&
          await button("Image ingredient").count()===(s.first?1:0), "Check start and end slots")
    const trigger=button("Settings trigger")
    const summary=norm(await read(trigger))
    check(summary.includes("Video · "+s.resolution+" · "+s.seconds+"s") && /\bx1$/.test(summary),
          "Check video type, resolution, duration and count")
    check(await button("Start generation").isEnabled(), "Generation is unavailable")
    await trigger.click()
    const family=button("Select model family")
    await family.waitFor({state:"visible",timeoutMs:4000})
    try {
      const state = await pw.domSnapshot()
      for (const name of ["Video","Frames",s.ratio,"x1"]) {
        check(state.includes('radio "'+name+'" [checked]'), "Wrong or unverified setting: "+name)
      }
      const model=norm((await read(family)).replace(/arrow_drop_down$/,""))
      const price=norm(await read(pw.getByRole("link",{name:/^\d+ credits?$/i})))
      check(/^\d+ credits?$/i.test(price) && model, "Read one exact credit quote")
      return {spec:s,model,credits:parseInt(price,10),ready:true}
    } finally {
      await tab.pressKey(null,"Escape")
    }
  }
  async function inspect(s) {
    project=await scope()
    prepared=undefined
    const q=await quote(s)
    prepared=JSON.stringify(q)
    checked=Date.now()
    return q
  }
  async function tiles() {
    return (await pw.domSnapshot()).split("\n")
      .map(line=>line.match(/^\s*- group "([^"]+)":/)).filter(Boolean).map(m=>m[1])
  }
  async function submit(ticket) {
    check(!inFlight, "Reconcile the current result first")
    check(ticket.action==="submit-once" && ticket.id && !used.has(ticket.id),"Already used or unarmed")
    const {spec, model, credits}=ticket
    check(prepared===JSON.stringify({spec,model,credits,ready:true}) && Date.now()-checked<120000,
          "Check the same project and quote again")
    check(prepared===JSON.stringify(await quote(spec)), "Settings or price changed")
    previous = await tiles()
    await composer()
    check(norm(await read(box))===spec.prompt, "Prompt changed")
    if (spec.last) await checkPair(spec,2)
    used.add(ticket.id)
    inFlight=true
    prepared=undefined
    await button("Start generation").click({timeoutMs:4000})
    return await pw.domSnapshot()
  }
  // Call after Flow reports completion. Open only a unique new tile, then verify history.
  async function openResult() {
    await scope()
    check(inFlight && previous,"No submission in this session, use verified history")
    const fresh=(await tiles()).filter(n=>!previous.includes(n))
    check(fresh.length===1, "Check progress or select the exact result from history")
    const group=pw.getByRole("group",{name:fresh[0],exact:true})
    const thumbnail=group.getByRole("img",{name:"Generated video thumbnail"})
    check(await thumbnail.count()===1,"Wait for the new video thumbnail")
    await thumbnail.click()
    await button("Download media").waitFor({state:"visible",timeoutMs:8000})
    return await pw.domSnapshot()
  }
  async function original(s) {
    await scope(true)
    const history=norm(await pw.domSnapshot())
    check(s.prompt.length>30 && history.includes(norm(s.prompt)), "Verify full prompt in result history")
    await button("Download media").click()
    const menu=pw.getByRole("menuitem",{name:s.resolution+" Original size",exact:true})
    await menu.waitFor({state:"visible",timeoutMs:3500})
    const [file]=await Promise.all([pw.waitForEvent("download",{timeoutMs:120000}),menu.click()])
    const path=await file.path()
    check(path,"Incomplete download")
    inFlight=false
    return path
  }
  return {setup,startFrame,endFrame,fill,inspect,submit,openResult,original}
}
if (typeof module!=="undefined") module.exports = flowBrowser
