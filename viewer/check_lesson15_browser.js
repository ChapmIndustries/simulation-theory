/* Use only a copy of the page in an empty offline directory. Node retains
 * the independent Python oracle. Check the actual SVG geometry too. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");
const {cases} = require("../tests/fixtures/walk_crossed_lab.json");
const cells = x => Number(x)/2**100;
const fmt = (x,d=8) => cells(x).toFixed(d).replace(/^-0\.0+$/,v=>v.slice(1)).replace("-","−");

async function check(browser,url) {
  const page=await browser.newPage({offline:true,reducedMotion:"reduce",viewport:{width:1300,height:960}});
  const errors=[], requests=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{ if (m.type()==="error") errors.push(m.text()); });
  page.on("request",r=>requests.push(r.url()));
  await page.goto(url);
  const el=id=>page.locator("#"+id);
  const read=id=>el(id).textContent();
  const click=id=>el(id).click();
  const tab=i=>page.locator('#tabs button[data-l="'+i+'"]');
  const guess=g=>page.locator('[data-cr="'+g+'"]');
  const hidden=async()=>{
    assert.ok(await el("crAsk").isVisible());
    assert.ok(await el("crResult").isHidden());
    for (const id of ["crHeading","crV","crForecast","crMap","crTrend","crStatus"])
      assert.equal(await read(id),"");
  };
  const fits=async()=>{
    const bad=await page.evaluate(()=>[document.documentElement,
      ...document.querySelectorAll("#crossLab,#crossLab button,#crScope,#crReadout,#crReadout div,.cr-field")]
      .filter(n=>n.clientWidth && n.scrollWidth>n.clientWidth+1).map(n=>n.id||n.className));
    assert.deepEqual(bad,[],"unexpected horizontal overflow");
  };
  const block=await read("block");
  assert.equal(await tab(14).textContent(),"15. Crossed fields");
  await tab(14).click();
  assert.equal(await page.evaluate(()=>document.activeElement.id),"crE");
  assert.ok(await el("gasView").isHidden());
  await hidden();
  await el("crE").press("ArrowRight");
  assert.equal(await el("crE").inputValue(),"2");
  await el("crE").press("ArrowLeft");
  await el("crB").press("Home");
  assert.equal(await el("crB").inputValue(),"-16");
  await el("crB").press("End");
  for (const g of ["north","steady","south"]) {
    await hidden();
    await guess(g).press("Enter");
    const heading=await read("crHeading");
    assert.ok(heading.startsWith(g==="south"?"Right.":"You chose"));
    assert.ok(heading.includes("Southward drift · Counterclockwise"));
    assert.equal(await page.evaluate(()=>document.activeElement.id),"crSummary");
    if (g!=="south") await click("crReset");
  }
  await fits();
  await el("crSeek").press("Home");
  assert.ok(await el("crPrev").isDisabled());
  await el("crSeek").press("ArrowRight");
  await click("crNext");
  assert.equal(await read("crTime"),"Tick 2 / 120");
  await click("crPrev");
  await click("crFlipE");
  assert.equal(await read("crTime"),"Tick 1 / 120");
  assert.equal(await read("crV"),"0.06142970");
  assert.match(await read("crHeading"),/Northward drift · Counterclockwise/);
  await click("crDefault");
  await click("crFlipB");
  assert.equal(await read("crV"),"0.06115308");
  assert.match(await read("crHeading"),/Northward drift · Clockwise/);
  assert.match(await read("crLaunch"),/opposite swirl/);
  await el("crNotes").locator("summary").click();
  await fits();

  let readings=0, vertices=0, centres=0;
  for (const [index,c] of cases.entries()) {
    if (index===5) await page.setViewportSize({width:360,height:780});
    if (index===10) await page.setViewportSize({width:320,height:750});
    const result=await page.evaluate(({e,b})=>{
      const at=id=>document.getElementById(id);
      function move(id,value) {
        at(id).value=value;
        at(id).dispatchEvent(new Event("input",{bubbles:true}));
      }
      move("crE",e);
      move("crB",b);
      const frames=[];
      for (let t=0; t<=120; t++) {
        move("crSeek",t);
        const points=["Map","Trend"].map(k=>{
          const dot=at("crDot"+k);
          return [dot.cx.baseVal.value,dot.cy.baseVal.value,at("crTrail"+k).points.length];
        });
        frames.push([at("crXY").textContent,at("crTime").textContent,points]);
      }
      const plots=["crMap","crTrend"].map(k=>{
        const svg=at(k);
        const points=s=>Array.from(svg.querySelector(s).points,p=>[p.x,p.y]);
        return [points(".cr-path"),points(".cr-centres")];
      });
      return {frames,plots,range:at("crMap").dataset.range,source:at("crSource").textContent,
        flips:[at("crFlipE").disabled,at("crFlipB").disabled],v:at("crV").textContent,
        forecast:at("crForecast").textContent, crossing:at("crCrossings").textContent,
        numbers:at("crNumbers").textContent};
    },{e:c.e,b:c.b});
    assert.equal(result.source.startsWith(c.published?"Original":"Exploration"),true);
    assert.deepEqual(result.flips,[!c.e,!c.b]);
    assert.equal(result.v,fmt(c.v[1]));
    assert.equal(result.forecast,c.b?(-c.e/c.b).toFixed(8).replace("-","−"):"No ratio");
    if (c.b) assert.ok(result.crossing.includes((c.turns>0?"+":"−")+Math.abs(c.turns)+"."));
    else assert.match(result.crossing,/point start/);
    assert.ok(result.numbers.includes(c.m.map(p=>fmt(p[1],5)).join(" → ")));
    const xs=c.path.map(p=>cells(p[0])), ys=c.path.map(p=>cells(p[1]));
    const mid=(Math.max(...xs)+Math.min(...xs))/2;
    const lo=Math.min(-2,Math.floor(Math.min(...ys)+1e-10)-1);
    const hi=Math.max(2,Math.ceil(Math.max(...ys)-1e-10)+1);
    assert.equal(result.range,[lo,hi].join(","));
    const scale=Math.min(210/(hi-lo),184/Math.max(4,Math.max(...xs)-Math.min(...xs)));
    function position(point,t,view) {
      const [x,y]=point.map(cells);
      return view ? [42+2*t,164-(y-lo)*144/(hi-lo)] : [115+(x-mid)*scale,131+((lo+hi)/2-y)*scale];
    }
    const close=(a,b)=>assert.ok(a.length===2 && a.every((v,i)=>Math.abs(v-b[i])<0.0001),
      "wrong graph position "+a+" expected "+b);
    for (const [t,p] of c.path.entries()) {
      const [xy,time,points]=result.frames[t];
      assert.equal(xy,"East "+fmt(p[0],3)+" · North "+fmt(p[1],3)+" cells");
      assert.equal(time,"Tick "+t+" / 120");
      for (const view of [0,1]) {
        const [x,y,count]=points[view];
        assert.equal(count,t+1);
        const expected=position(p,t,view);
        close([x,y],expected);
        close(result.plots[view][0][t],expected);
        vertices++;
      }
      readings++;
    }
    for (const view of [0,1]) for (const [j,p] of c.m.entries()) {
      close(result.plots[view][1][j],position(p,19+40*j,view));
      centres++;
    }
    await fits();
  }
  assert.ok(await el("crNext").isDisabled());
  await click("crDefault");
  await click("crVerify");
  await page.waitForFunction(()=>document.getElementById("crVerify").textContent==="Rebuild this track",
    null,{timeout:420000});
  assert.equal(await read("crStatus"),"All 121 positions match. Showing the rebuilt track.");
  assert.equal(await read("crV"),"−0.06115253");
  await click("crPlay");
  await page.waitForFunction(()=>+document.getElementById("crSeek").value>0 && +document.getElementById("crSeek").value<120);
  await click("crPlay");
  const paused=await read("crTime");
  await page.waitForTimeout(300);
  assert.equal(await read("crTime"),paused);
  await el("crSeek").press("End");
  await click("crPrev");
  await click("crPlay");
  await page.waitForFunction(()=>document.getElementById("crPlay").textContent==="Play");
  assert.equal(await read("crTime"),"Tick 120 / 120");
  await page.evaluate(()=>{ for(const id of ["crVerify","crFlipE"]) document.getElementById(id).click(); });
  assert.equal(await read("crV"),"0.06142970");
  assert.equal(await read("crStatus"),"");
  await page.evaluate(()=>{ for(const id of ["crVerify","crPlay","openTurn"]) document.getElementById(id).click(); });
  const stopped=await read("crTime");
  await page.waitForTimeout(300);
  assert.equal(await read("crTime"),stopped);
  assert.equal(await read("crStatus"),"Check stopped.");
  assert.equal(await read("crPlay"),"Play");
  assert.ok(await el("crossLab").isHidden());
  await click("openCross");
  await click("crQuiz");
  assert.equal(await el("qjump").inputValue(),"45");
  await page.locator('[data-qa="0"]').click();
  assert.equal(await read("qscore"),"Score 1 of 1 answered (48 questions)");
  await click("openCross");
  await click("crReset");
  await hidden();
  await fits();
  await tab(16).click();
  assert.equal(await read("qscore"),"Score 1 of 1 answered (48 questions)");
  await tab(0).click();
  assert.equal(await read("block"),block);
  assert.equal(await read("play"),"Play");
  assert.deepEqual(errors,[]);
  assert.deepEqual(requests.filter(u=>!u.startsWith("blob:")),[url]);
  assert.deepEqual([readings,vertices,centres],[1815,3630,90]);
  console.log(JSON.stringify({offline:true,errors,settings:15,readings,vertices,centres,replayed:121,
    predictions:3,keyboard:true,reversals:true,narrow:true,navigation:true,cancellation:true,quiz:true}));
}

(async()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),"explorer15-"));
  let browser;
  try {
    const html=path.join(dir,"explorer.html");
    fs.copyFileSync(path.join(__dirname,"explorer.html"),html);
    assert.ok(fs.statSync(html).size<1800000);
    browser=await chromium.launch();
    await check(browser,pathToFileURL(html).href);
  } finally {
    if (browser) await browser.close();
    fs.rmSync(dir,{recursive:true,force:true});
  }
})().catch(e=>{ console.error(e); process.exitCode=1; });
