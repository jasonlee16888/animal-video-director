// Offline Start / End slot fixture. No browser launch, file upload, or generation.
const assert = require("node:assert/strict")
const path = require("node:path")
const driver = require(process.argv[2] ? path.resolve(process.argv[2])
  : "../skills/animal-video-director/scripts/flow_browser.js")
const spec = {take:"T01", prompt:"The same wet paw stays beneath the fuselage throughout the lift.",
  seconds:8, ratio:"16:9", resolution:"720p", outputs:1,
  first:"low.jpg", image_sha256:"a".repeat(64), last:"high.jpg", last_image_sha256:"b".repeat(64)}

function fixture(auto=false) {
  const state = {images:[], prompt:"", files:[], clicked:0, options:[]}
  function locator(role,{name}, index) {
    return {
      nth(i) { return locator(role,{name},i) },
      getByRole(sub,args) {
        assert.equal(name, "Image ingredient")
        assert.equal(args.name, "Ingredient image")
        return locator(sub,args,index)
      },
      async getAttribute(attr) {
        if (attr==="src") return state.images[index]
        return attr==="aria-pressed" ? "false" : "true"
      },
      async isVisible() {
        if (name==="Clear prompt") return Boolean(state.prompt || state.images.length)
        if (name==="Start") return !state.images.length
        if (name==="End") return state.images.length<2
        if (name==="Image ingredient" || name==="Ingredient image") return Boolean(state.images[index])
        if (role==="option") return state.options.includes(name)
        return true
      },
      async count() {
        if (name==="Image ingredient") return state.images.length
        return Number(await this.isVisible())
      },
      async isEnabled() { return !!state.prompt },
      async waitFor() { assert(await this.isVisible(),String(name)) },
      async innerText() {
        if (role==="textbox") return state.prompt
        if (role==="link") return "10 credits"
        if (name==="Settings trigger") return "Video · 720p · 8s x1"
        if (name==="Select model family") return "Test model"
        assert.fail(String(name))
      },
      async click() {
        if (name==="Start" || name==="End") state.slot=name
        if (name==="Upload media") assert(state.waiting)
        if (role==="option") state.choice=name
        if (name==="Add to prompt") {
          assert.equal(state.slot, state.images.length ? "End":"Start")
          state.images.push(state.choice)
        }
        if (name==="Start generation") state.clicked++
      }
    }
  }
  const api = driver({
    url:async()=>"https://flow.google.com/project/mock", pressKey:async()=>{},
    paste:async(_,text)=>{state.prompt=text},
    playwright:{getByRole:locator,
      domSnapshot:async()=>["Video","Frames",spec.ratio,"x1"].map(n=>'- radio "'+n+'" [checked]:').join("\n"),
      async waitForEvent(event) {
        assert.equal(event,"filechooser")
        state.waiting=true
        return {setFiles:async([file])=>{
          state.waiting=false
          state.files.push(file)
          state.options.push(path.basename(file))
          if (auto) state.images.push(path.basename(file))
        }}
      }
    }
  })
  return {state,api}
}

async function main(){
  const first="/test/low.jpg", last="/test/high.jpg"
  for (const mode of ["swap","missing","duplicate","change","valid","auto","reuse"]) {
    const {state,api}=fixture(mode==="auto")
    await api.setup(spec)
    await assert.rejects(api.endFrame(spec,last,spec.last_image_sha256))
    await assert.rejects(api.startFrame(spec,first,spec.last_image_sha256))
    const reuse=mode==="reuse"
    if (reuse) state.options.push(spec.first,spec.last)
    await api.startFrame(spec,reuse?null:first,spec.image_sha256)
    await api.fill(spec)
    await assert.rejects(api.inspect(spec))
    await assert.rejects(api.endFrame(spec,last,spec.image_sha256))
    await api.endFrame(spec,reuse?null:last,spec.last_image_sha256)
    assert.deepEqual(state.images,[spec.first,spec.last])
    assert.deepEqual(state.files,reuse?[]:[first,last])
    const quote=await api.inspect(spec)
    const ticket = {...quote,action:"submit-once",id:"one"}
    if (mode==="swap") state.images.reverse()
    if (mode==="missing") state.images.pop()
    if (mode==="duplicate") state.images[1]=state.images[0]
    if (mode==="change") state.images[1]="another.jpg"
    if (["valid","auto","reuse"].includes(mode)) {
      await api.submit(ticket)
      await assert.rejects(api.submit(ticket))
      assert.equal(state.clicked,1)
    } else {
      await assert.rejects(api.submit(ticket))
      assert.equal(state.clicked,0)
    }
  }
  console.log("PASS: ordered pair upload, file verification, auto-attach, reuse and pre-click slot checks.")
}
main().catch(e=>{console.error(e); process.exitCode=1})
