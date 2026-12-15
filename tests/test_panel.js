"use strict";
const fs = require('fs'), vm = require('vm'), assert = require('node:assert/strict');
const html = fs.readFileSync('panel/index.html','utf8');
assert.equal((html.match(/<button\b/g)||[]).length,2);
const nodes = {};
for (const id of ['power','play','volume','camera','status','cameraStatus','progress','hint','volumeValue']) {
  nodes[id] = {disabled:false,value:id==='camera'?'0':'50',textContent:'', handlers:{},
    addEventListener(event,fn){this.handlers[event]=fn;}};
}
let client, tick, beforeUnload, visibilityChange;
class FakeClient {
  constructor(spawn,exe,notify) {this.notify=notify;this.sent=[];this.stopped=false;client=this;assert.match(exe,/SpotifyPalmHelper\.exe$/);}
  start(){this.notify({event:'ready'});}
  send(command){this.sent.push(command);}
  tick(){}
  stop(){this.stopped=true;}
}
const context={document:{getElementById:id=>nodes[id],hidden:false,
    addEventListener(event,fn){visibilityChange=fn;}},
  window:{location:{pathname:'/C:/Users/Editor%20Test/panel/index.html'},SpotifyPalmClient:FakeClient,
    addEventListener(event,fn){beforeUnload=fn;}},
  cep_node:{process:{platform:'win32'},require:name=>name==='path'?require('path').win32:{spawn(){}}},
  setInterval:fn=>{tick=fn;},Date};
vm.runInNewContext(fs.readFileSync('panel/panel.js','utf8'),context);
assert.equal(nodes.power.textContent,'Activar gestos');
nodes.power.handlers.click();assert.equal(client.sent.at(-1).cmd,'start');
assert.equal(client.sent.at(-1).camera,0);
client.notify({event:'state',active:true,busy:false,progress:.5,status:'ok',volume:55});
assert.equal(nodes.power.textContent,'Desactivar');assert.equal(nodes.camera.disabled,true);
nodes.power.handlers.click();assert.equal(client.sent.at(-1).cmd,'stop');
client.notify({event:'state',active:false,busy:false,progress:0,status:'off',volume:55});
assert.equal(nodes.power.textContent,'Activar gestos');
nodes.play.handlers.click();assert.equal(client.sent.at(-1).cmd,'toggle');
nodes.volume.value='20';nodes.volume.handlers.input();nodes.volume.handlers.change();
assert.equal(client.sent.at(-1).value,20);
client.notify({event:'fatal',message:'crash'});assert.equal(client.stopped,true);
assert.equal(nodes.play.disabled,true);assert.equal(nodes.power.textContent,'Reintentar auxiliar');
nodes.power.handlers.click();assert.equal(nodes.power.textContent,'Activar gestos');
context.document.hidden=true;visibilityChange();assert.equal(client.stopped,true);
assert.equal(nodes.power.textContent,'Reintentar auxiliar');
context.document.hidden=false;nodes.power.handlers.click();
beforeUnload();assert.equal(client.stopped,true);
console.log('Panel DOM: two buttons, activation, stop, slider, crash/retry, close passed');
