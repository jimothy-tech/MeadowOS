import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { strict as assert } from 'node:assert';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

// Isolated Chromium test, with its debugger available only on private pipes.
const profile=mkdtempSync(resolve(tmpdir(),'meadow-browser-'));
const browser = spawn('chromium', [
  '--headless','--disable-gpu','--no-first-run','--no-default-browser-check',
  '--disable-background-networking','--user-data-dir='+profile,
  '--remote-debugging-pipe'
], {stdio:['ignore','ignore','inherit','pipe','pipe']});
let index=0, buffer='',sessionId;
const pending = new Map(), errors=[];
function call(method,params={}) {
  const id=++index;
  return new Promise((accept,reject)=>{
    pending.set(id,{accept,reject});
    browser.stdio[3].write(JSON.stringify({method,params,id,sessionId})+'\0');
  });
}
browser.stdio[4].on('data',chunk=>{
  buffer+=chunk.toString();
  const messages=buffer.split('\0');
  buffer=messages.pop();
  for (const raw of messages) {
    const m=JSON.parse(raw);
    if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);
    if(!m.id)continue;
    const fn=pending.get(m.id);
    pending.delete(m.id);
    if(m.error)fn.reject(m.error);
    else fn.accept(m.result);
  }
});
async function evaluate(expression){
  const value=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  if(value.exceptionDetails)throw Error(JSON.stringify(value.exceptionDetails));
  return value.result.value;
}
async function capture(name) {
  await evaluate('Promise.all([...document.images].map(i=>i.decode())).then(()=>document.fonts.ready).then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))');
  const shot=await call('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:1920,height:1080,scale:1}});
  writeFileSync(name+'.png',Buffer.from(shot.data,'base64'));
}
try {
  const {targetId}=await call('Target.createTarget',{url:'about:blank'});
  sessionId=(await call('Target.attachToTarget',{targetId,flatten:true})).sessionId;
  await call('Page.enable');
  await call('Runtime.enable');
  await call('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});
  await call('Page.navigate',{url:pathToFileURL(resolve('MeadowOS-Seasons.html')).href+'?still'});
  await evaluate(`new Promise(r=>document.readyState==='complete'?r(true):window.addEventListener('load',()=>r(true)))`);
  await evaluate(`byId('controls').style.display='none';resize();true`);
  for(let season=0;season<4;season++){
    await evaluate(`seasons[${season}].click();growth=4;night=${season===1};updateScene();true`);
    await capture(['Spring','Summer','Autumn','Winter'][season]);
    assert.equal(await evaluate('byId("garden").naturalWidth'),156);
  }
  await evaluate('seasons[0].click();byId("post").click();true');
  assert.equal(await evaluate('inbox.hidden'),false);
  await evaluate('byId("read").click();true');
  assert.equal(await evaluate('byId("post").dataset.unread'),'false');
  await evaluate('byId("test").click();true');
  assert.equal(await evaluate('byId("count").textContent'),'1 new');
  await evaluate('for(let n=0;n<5;n++)byId("garden").click();true');
  assert.equal(await evaluate('byId("count").textContent'),'1 new');
  await evaluate('Promise.all(inbox.getAnimations().map(a=>a.finished)).then(()=>true)');
  await capture('Mailbox');
  await evaluate('inbox.hidden=true; cycleTicks=42;updateScene();true');
  await capture('Farmer');
  assert.equal(await evaluate('gardenFrame(growth,tripTime())'),'pick5');
  assert.equal(await evaluate('byId("count").textContent'),'1 new');
  for (const kind of ['menu','files']){
    await evaluate(`${kind}.click();new Promise(r=>setTimeout(()=>r(true),300))`);
    assert.equal(await evaluate('pane.dataset.kind'),kind);
    assert.equal(await evaluate('pane.width===windows[shown].width'),true);
    await capture(kind==='menu'?'Sunflower-Menu':'Files');
  }
  assert.equal(await evaluate('byId("motion").click();new Promise(r=>setTimeout(()=>r(elapsed>0),600))'),true);
  assert.equal(await evaluate('byId("motion").click();const frozen=elapsed;new Promise(r=>setTimeout(()=>r(elapsed===frozen),400))'),true);
  assert.deepEqual(errors,[]);
  console.log('Seasons, growth, mail, pixel transitions, pause/resume verified.');
} finally {
  browser.kill();
  browser.once('close',()=>rmSync(profile,{recursive:true,force:true}));
}
