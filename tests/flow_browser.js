// Offline contract test. A synthetic browser tab, no real account or generation.
const assert = require("node:assert/strict")
const path = require("node:path")
const driver = require(process.argv[2] ? path.resolve(process.argv[2])
  : "../skills/animal-video-director/scripts/flow_browser.js")

const spec = {take:"C01", prompt:"Two rabbits angle their ears towards an outdoor cinema screen.",
  seconds:8, ratio:"16:9", resolution:"720p", outputs:1, first:"frame.jpg"}

function fixture() {
  const s = {url:"https://flow.google.com/u/1/project/sample", price:10, model:"Veo 3.1 - Lite",
    prompt:"", first:false, history:spec.prompt, clicks:0, downloads:0, tiles:["Previous"]}
  const snapshot = () => s.url.includes("/edit/") ? "- text: "+s.history :
    [...s.tiles.map(n=>'- group "'+n+'":'), ...["Video","Frames",spec.ratio,"x1"]
      .map(n=>'- radio "'+n+'" [checked]:')].join("\n")
  function locator(role,{name}) {
    return {
      getByRole(sub,args) {
        assert.equal(role,"group")
        assert.equal(name,"New")
        return locator(sub,args)
      },
      async getAttribute(attr) { return attr==="aria-pressed" ? "false" : "true" },
      async isVisible() {
        if (name==="Clear prompt") return Boolean(s.prompt || s.first)
        if (name==="Image ingredient") return s.first
        return true
      },
      async count() { return Number(await this.isVisible()) },
      async isEnabled() { return !!s.prompt },
      async waitFor() { assert(await this.isVisible()) },
      async innerText() {
        if (role==="textbox") return s.prompt
        if (role==="link") return s.price+" credits"
        if (name==="Settings trigger") return "Video · 720p · 8s\ncrop_16_9\nx1"
        if (name==="Select model family") return s.model+"\narrow_drop_down"
        assert.fail(String(name))
      },
      async click() {
        if (name==="Add to prompt") s.first=true
        if (name==="Start generation") {
          s.clicks++
          if (s.timeout) throw Error("lost response")
          s.tiles.unshift("New")
        }
        if (name==="Generated video thumbnail") s.url+="/edit/clip"
        if (role==="menuitem") {
          assert.equal(name,"720p Original size")
          assert(s.waiting)
          s.downloads++
        }
      },
    }
  }
  const api = driver({
    url:async()=>s.url, pressKey:async()=>{}, paste:async(_,text)=>{s.prompt=text},
    playwright:{getByRole:locator,domSnapshot:async()=>snapshot(), async waitForEvent(event) {
      assert.equal(event,"download")
      s.waiting=true
      return {path:async()=>"/downloads/tmp-uuid"}
    }},
  })
  async function prepare() {
    await api.setup(spec)
    await api.startFrame(spec)
    await api.fill(spec)
    const q = await api.inspect(spec)
    assert.deepEqual(q,{spec,model:s.model,credits:s.price,ready:true})
    assert.equal(s.clicks,0)
    return {action:"submit-once",id:"job1",spec:q.spec,model:q.model,credits:q.credits}
  }
  return {s,api,prepare}
}

async function main() {
  for (const change of [{price:11},{model:"Other model"},{prompt:"Different shot"},
                         {url:"https://flow.google.com/u/1/project/wrong"},{first:false}]) {
    const {s,api,prepare}=fixture()
    const ticket=await prepare()
    Object.assign(s,change)
    await assert.rejects(api.submit(ticket))
    assert.equal(s.clicks,0)
  }
  for (const mode of ["success","ambiguous","wrong clip","timeout"]) {
    const {s,api,prepare}=fixture()
    const ticket=await prepare()
    if (mode==="timeout") {
      s.timeout=true
      await assert.rejects(api.submit(ticket),/lost response/)
    } else await api.submit(ticket)
    await assert.rejects(api.submit(ticket))
    assert.equal(s.clicks,1)
    if (mode==="ambiguous") {
      s.tiles.push("Another")
      await assert.rejects(api.openResult())
    } else if (mode!=="timeout") {
      await api.openResult()
      if (mode==="wrong clip") {
        s.history="A squirrel runs across the field."
        await assert.rejects(api.original(spec))
      } else assert.equal(await api.original(spec),"/downloads/tmp-uuid")
    }
    assert.equal(s.downloads,mode==="success"?1:0)
  }
  console.log("PASS: Flow browser preflight, single click, uncertain response, result identity and original download.")
}
main().catch(e=>{console.error(e); process.exitCode=1})
