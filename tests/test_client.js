"use strict";
const assert = require("node:assert/strict");
const EventEmitter = require("node:events");
const Client = require("../panel/client.js");
let now = 0, child, events = [];
function spawn(exe, args, options) {
  assert.equal(options.windowsHide, true);
  child = new EventEmitter();
  child.stdin = new EventEmitter();
  child.stdout = new EventEmitter(); child.stderr = new EventEmitter();
  child.sent = []; child.killed = 0;
  child.stdin.write = data => child.sent.push(JSON.parse(data));
  child.stdin.end = child.stdin.write;
  child.kill = () => child.killed++;
  return child;
}
const client = new Client(spawn, "helper.exe", e => events.push(e), () => now);
client.start(); const first = child;
assert.equal(first.sent[0].cmd, "heartbeat");
first.stdout.emit("data", Buffer.from('{"event":"rea'));
first.stdout.emit("data", Buffer.from('dy"}\n'));
assert.equal(client.ready,true);
client.send({cmd:"toggle"}); assert.equal(first.sent.at(-1).cmd,"toggle");
client.stop(); assert.equal(first.killed,1); assert.equal(client.ready,false);
client.start(); const second = child;
first.emit("exit",0); assert.equal(client.child,second); // stale exit cannot kill replacement
second.stdout.emit("data", Buffer.from('{"event":"ready"}\n'));
now=16000; client.tick(); assert.equal(second.killed,1);
assert.match(events.at(-1).message,/sin respuesta/);
client.start(); child.stdout.emit("data",Buffer.from('invalid\n'));
assert.equal(client.child,null);
client.start(); child.stdin.emit("error",new Error("pipe"));
assert.equal(client.child,null);
client.start(); child.emit("exit",1); assert.equal(client.child,null);
client.start(); child.stdout.emit("data",Buffer.from('x'.repeat(65537)));
assert.equal(client.child,null);
console.log("8 transport/lifecycle scenarios passed");
